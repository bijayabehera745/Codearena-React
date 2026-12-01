"""Engine tests for the typed-signature codegen (no Docker, no DB)."""
import subprocess
import sys
from datetime import timedelta
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from judge import signatures as S
from judge.models import Problem, Submission, TestCases, UserProfile
from judge.tasks import evaluate_submission, expire_stale_submissions, reset_ai_quota
from seed.catalog import all_problems


def _run_python(sig, code, args):
    src = S.driver_python(sig, code)
    r = subprocess.run([sys.executable, '-c', src],
                       input=S.encode_stdin(args), capture_output=True, text=True, timeout=15)
    return r.returncode, r.stdout.strip()


class SignatureCodegenTests(SimpleTestCase):
    def test_two_sum_int_array(self):
        sig = {'function': 'twoSum',
               'params': [{'name': 'nums', 'type': 'int[]'}, {'name': 'target', 'type': 'int'}],
               'returns': 'int[]'}
        code = ("class Solution:\n"
                "    def twoSum(self, nums, target):\n"
                "        seen = {}\n"
                "        for i, n in enumerate(nums):\n"
                "            if target - n in seen: return [seen[target - n], i]\n"
                "            seen[n] = i\n"
                "        return []\n")
        rc, out = _run_python(sig, code, [[2, 7, 11, 15], 9])
        self.assertEqual(rc, 0)
        self.assertEqual(S.canonical(out), S.canonical('[0,1]'))

    def test_tree_level_order_input(self):
        sig = {'function': 'maxDepth', 'params': [{'name': 'root', 'type': 'TreeNode'}], 'returns': 'int'}
        code = ("class Solution:\n"
                "    def maxDepth(self, root):\n"
                "        if not root: return 0\n"
                "        return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))\n")
        rc, out = _run_python(sig, code, [[3, 9, 20, None, None, 15, 7]])
        self.assertEqual((rc, out), (0, '3'))

    def test_validate_rejects_unsupported_type(self):
        with self.assertRaises(ValueError):
            S.validate({'function': 'f', 'params': [{'name': 'x', 'type': 'float'}], 'returns': 'int'})

    def test_canonical_is_whitespace_insensitive(self):
        self.assertEqual(S.canonical('[0, 1]'), S.canonical('[0,1]'))

    def test_stub_generation_all_languages(self):
        sig = {'function': 'solve', 'params': [{'name': 'nums', 'type': 'int[]'}], 'returns': 'bool'}
        for lang in ('python', 'cpp', 'java'):
            self.assertIn('solve', S.stub(sig, lang))

    def test_python_editor_annotations_load_for_entire_catalog(self):
        for problem in all_problems():
            sig = problem['signature']
            with self.subTest(problem=problem['slug']):
                # Evaluate class definitions exactly as the driver does before reading stdin.
                source = S.driver_python(sig, S.stub(sig, 'python')).split('lines = sys.stdin.read()')[0]
                exec(source, {})
                self.assertTrue(any(not t.get('sample') for t in problem['tests']))

    def test_two_sum_compares_indices_as_an_unordered_pair(self):
        sig = all_problems()[0]['signature']
        self.assertTrue(S.matches(sig, '[1, 0]', '[0,1]'))
        for wrong in ('[0,0]', '[true,0]', '[1]', '"[1,0]"'):
            self.assertFalse(S.matches(sig, wrong, '[0,1]'))
        self.assertFalse(S.matches({}, '[1,0]', '[0,1]'))


@override_settings(JUDGE_VERIFIED_ONLY=True, SECURE_SSL_REDIRECT=False)
class ReleaseContractTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='learner')
        self.client.force_authenticate(self.user)
        self.prob = Problem.objects.create(title='Two Sum', slug='two-sum', difficulty='E',
            signature=all_problems()[0]['signature'], verification_status='verified')
        self.body = {'problem': self.prob.id, 'code': 'class Solution: pass', 'language': 'python'}

    def test_only_published_problems_can_be_opened_or_judged(self):
        draft = Problem.objects.create(title='Draft', slug='draft', difficulty='E')
        self.assertEqual(self.client.get('/api/problems/').data['count'], 1)
        self.assertEqual(self.client.get('/api/problems/slug/draft/').status_code, 404)
        for route in ('submissions', 'run'):
            self.assertEqual(self.client.post(f'/api/{route}/', {**self.body, 'problem': draft.pk}).status_code, 400)

    def test_company_filter_matches_a_whole_tag(self):
        self.prob.companies = ['One Company']
        self.prob.save(update_fields=['companies'])
        self.assertEqual(self.client.get('/api/problems/', {'company': 'One Company'}).data['count'], 1)
        self.assertEqual(self.client.get('/api/problems/', {'company': 'One'}).data['count'], 0)

    def test_submission_status_and_historical_hidden_details(self):
        submission = Submission.objects.create(problem=self.prob, user=self.user, code='example', status='WA',
            detail={'case': 2, 'total': 3, 'input': 'private', 'expected': 'private', 'got': 'private'})
        url = f'/api/submissions/{submission.pk}/'
        for path in (url, url + 'status/'):
            self.assertEqual(self.client.get(path).data['detail'], {'case': 2, 'total': 3})
        self.assertEqual(self.client.patch(url, {'code': 'new'}).status_code, 405)
        self.client.force_authenticate(User.objects.create_user(username='other'))
        self.assertEqual(self.client.get(url + 'status/').status_code, 404)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(url + 'status/').status_code, 401)

    @patch('judge.views.run_code.delay')
    @patch('judge.views.AsyncResult')
    def test_run_poll_is_owner_bound_and_receives_sample_expectations(self, result, publish):
        TestCases.objects.create(problem=self.prob, input_data='[1,2]\n3', expected_output='[0,1]',
                                 is_sample=True, is_hidden=False)
        publish.return_value.id = 'test-job'
        result.return_value.ready.return_value = False
        response = self.client.post('/api/run/', self.body)
        self.assertEqual(response.status_code, 202)
        self.assertEqual(publish.call_args.args[-1], ['[0,1]'])
        url = f"/api/run/{response.data['task_id']}/"
        self.assertEqual(self.client.get(url).data['state'], 'PENDING')
        self.client.force_authenticate(User.objects.create_user(username='other'))
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_empty_case_set_and_expired_jobs_cannot_be_accepted(self):
        s = Submission.objects.create(problem=self.prob, user=self.user, code='example')
        evaluate_submission.run(s.pk)
        s.refresh_from_db()
        self.assertEqual(s.status, 'IE')
        Submission.objects.filter(pk=s.pk).update(status='P', submitted_at=timezone.now()-timedelta(hours=1))
        self.assertEqual(expire_stale_submissions.run(), 1)

    @patch.dict('os.environ', {'GEMINI_API_KEY': 'local-test'})
    @patch('judge.views.genai_client.Client')
    def test_hint_reservation_refund_and_daily_rollover(self, provider):
        model = provider.return_value.__enter__.return_value.models
        model.generate_content.return_value.text = 'Test hint'
        body = {'problem_id': self.prob.pk, 'code': 'example'}
        self.assertEqual(self.client.post('/api/ai-review/', body).data['debugs_remaining'], 4)
        model.generate_content.side_effect = RuntimeError('provider unavailable')
        self.assertEqual(self.client.post('/api/ai-review/', body).status_code, 503)
        self.assertEqual(UserProfile.objects.get(user=self.user).ai_debugs_remaining, 4)
        UserProfile.objects.update(quota_day=timezone.localdate()-timedelta(days=1))
        reset_ai_quota.run()
        self.assertEqual(UserProfile.objects.get(user=self.user).ai_debugs_remaining, 5)
