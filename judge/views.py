from rest_framework import mixins, viewsets, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.db import connection, IntegrityError
from django.core import signing
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework.decorators import action
from .models import Problem, Submission, UserProfile
from . import signatures as S
from .serializers import (MAX_CODE_LENGTH,
                          ProblemSerializer,
                          ProblemDetailSerializer,
                          RunSerializer,
                          SubmissionSerializer,
                          visible_detail)
import os
from google import genai as genai_client
from google.genai import types as genai_types
from .tasks import DAILY_AI_QUOTA, evaluate_submission, run_code
from rest_framework.pagination import PageNumberPagination
from django.db.models import BooleanField, F
from django.db.models.expressions import RawSQL
from kombu.exceptions import OperationalError
from redis.exceptions import RedisError
from celery.result import AsyncResult
from core.celery import app as celery_app


RUN_TOKEN_SALT = 'judge.run'


#  Helper: get or create UserProfile safely 
def get_or_create_profile(user):
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={'ai_debugs_remaining': 5}
    )
    today = timezone.localdate()
    if profile.quota_day < today:
        UserProfile.objects.filter(pk=profile.pk, quota_day__lt=today).update(
            quota_day=today, ai_debugs_remaining=DAILY_AI_QUOTA)
        profile.refresh_from_db()
    return profile


#  Auth: Register 
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username', '')
        email = request.data.get('email', '')
        password = request.data.get('password', '')
        if not all(isinstance(v, str) for v in (username, email, password)):
            return Response({'error': 'Invalid account fields.'}, status=400)
        username, email = username.strip(), email.strip()

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            validate_password(password, User(username=username, email=email))
            User._meta.get_field('username').clean(username, None)
            User._meta.get_field('email').clean(email, None)
        except ValidationError as exc:
            return Response({'error': ' '.join(exc.messages)}, status=400)

        try:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
        except IntegrityError:
            return Response(
                {'error': 'Username already taken.'},
                status=status.HTTP_409_CONFLICT
            )

        # Create profile immediately
        profile = get_or_create_profile(user)

        # Return tokens so user is logged in right after registering
        refresh = RefreshToken.for_user(user)
        return Response({
            'access':   str(refresh.access_token),
            'refresh':  str(refresh),
            'user': {
                'id':       user.id,
                'username': user.username,
                'email':    user.email,
                'ai_debugs_remaining': profile.ai_debugs_remaining,
            }
        }, status=status.HTTP_201_CREATED)


#  Auth: Login 
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username', '')
        password = request.data.get('password', '')
        if not isinstance(username, str) or not isinstance(password, str):
            return Response({'error': 'Invalid credentials.'}, status=400)
        username = username.strip()

        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {'error': 'Invalid username or password.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        profile = get_or_create_profile(user)
        refresh = RefreshToken.for_user(user)

        return Response({
            'access':  str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id':                  user.id,
                'username':            user.username,
                'email':               user.email,
                'ai_debugs_remaining': profile.ai_debugs_remaining,
            }
        })


#  Auth: Logout (blacklist refresh token) 
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass  # Token already invalid
        return Response({'message': 'Logged out.'}, status=status.HTTP_200_OK)


#  Auth: Current user info 
class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = get_or_create_profile(request.user)
        return Response({
            'id':                  request.user.id,
            'username':            request.user.username,
            'email':               request.user.email,
            'ai_debugs_remaining': profile.ai_debugs_remaining,
        })


#  Problems
class ProblemPagination(PageNumberPagination):
    page_size = 25  # Number of problems per load
    page_size_query_param = 'page_size'
    max_page_size = 100


class ProblemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Problem.objects.all()
    serializer_class = ProblemSerializer
    permission_classes = [AllowAny]
    pagination_class = ProblemPagination

    def get_serializer_class(self):
        if self.action in ('retrieve', 'by_slug'):
            return ProblemDetailSerializer
        return ProblemSerializer

    def get_queryset(self):
        queryset = Problem.objects.published().order_by('id')
        difficulty = self.request.query_params.get('difficulty')
        search = self.request.query_params.get('search')
        company = self.request.query_params.get('company')
        verified = self.request.query_params.get('verified')

        if verified in ('1', 'true', 'True'):
            queryset = queryset.filter(verification_status='verified')

        if difficulty and difficulty != 'ALL':
            queryset = queryset.filter(difficulty=difficulty)

        if search:
            # Tip: Searching only in title is much faster for 1800+ rows
            queryset = queryset.filter(title__icontains=search)

        if company:
            if connection.vendor == 'sqlite':
                queryset = queryset.filter(RawSQL(
                    'EXISTS (SELECT 1 FROM json_each(companies) WHERE value = %s)',
                    [company], output_field=BooleanField()))
            else:
                queryset = queryset.filter(companies__contains=[company])

        return queryset

    @action(detail=False, url_path=r'slug/(?P<slug>[-\w]+)')
    def by_slug(self, request, slug=None):
        try:
            problem = Problem.objects.published().get(slug=slug)
        except Problem.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(self.get_serializer(problem).data)


#  Submissions
class SubmissionViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]
    throttle_scope = 'submit'

    def get_throttles(self):
        return super().get_throttles() if self.action == 'create' else []

    def get_queryset(self):
        """Each user only sees their own submissions."""
        qs = Submission.objects.filter(
            user=self.request.user
        ).select_related('problem', 'user').order_by('-submitted_at')
        problem = self.request.query_params.get('problem')
        if problem:
            if not problem.isdecimal():
                return qs.none()
            qs = qs.filter(problem_id=problem)
        return qs

    def perform_create(self, serializer):
        submission = serializer.save(user=self.request.user)
        try:
            evaluate_submission.delay(submission.id)
        except (OperationalError, RedisError):
            submission.status = 'IE'
            submission.save(update_fields=['status'])


#  Submission Status (public, poll-safe) 
class SubmissionStatusView(APIView):
    """Return a verdict to the submission owner."""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            s = Submission.objects.get(pk=pk, user=request.user)
        except Submission.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response({
            'id':             s.id,
            'status':         s.status,
            'execution_time': s.execution_time,
            'detail':         visible_detail(s.detail),
            'problem':        s.problem_id,
            'language':       s.language,
            'submitted_at':   s.submitted_at,
        })


#  Solved / attempted problem ids for the current user 
class SolvedProblemsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        subs = Submission.objects.filter(user=request.user).values_list('problem_id', 'status')
        solved, attempted = set(), set()
        for pid, st in subs:
            attempted.add(pid)
            if st == 'A':
                solved.add(pid)
        return Response({'solved': sorted(solved), 'attempted': sorted(attempted - solved)})



#  Run (ad-hoc, not persisted): execute against samples / custom input 
class RunView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = 'submit'

    def post(self, request):
        payload = RunSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        data = payload.validated_data
        problem = data['problem']
        custom_input = data.get('stdin')
        if not problem.signature:
            return Response({'error': 'Run is only available for signature problems.'},
                            status=status.HTTP_400_BAD_REQUEST)

        expected = None
        if custom_input is not None:
            try:
                inputs = [S.normalize_stdin(problem.signature, custom_input)]
            except (TypeError, ValueError, RecursionError) as exc:
                return Response({'error': str(exc)[:180]}, status=400)
        else:
            cases = list(problem.test_cases.filter(is_sample=True, is_hidden=False).order_by('pk'))
            inputs = [tc.input_data for tc in cases]
            expected = [tc.expected_output for tc in cases]
        if not inputs:
            return Response({'error': 'No sample cases to run.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            task = run_code.delay(data['language'], problem.signature, data['code'], inputs,
                                  problem.time_limit, problem.memory_limit, expected)
        except (OperationalError, RedisError):
            return Response({'error': 'Judge unavailable.'}, status=503)
        token = signing.dumps([request.user.pk, task.id], salt=RUN_TOKEN_SALT)
        return Response({'task_id': token}, status=status.HTTP_202_ACCEPTED)


class RunStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, task_id):
        try:
            owner, job_id = signing.loads(task_id, salt=RUN_TOKEN_SALT, max_age=3600)
        except signing.BadSignature:
            return Response({'error': 'Run unavailable.'}, status=404)
        if owner != request.user.pk:
            return Response({'error': 'Run unavailable.'}, status=404)
        res = AsyncResult(job_id, app=celery_app)
        if not res.ready():
            return Response({'state': 'PENDING'})
        if res.failed():
            return Response({'state': 'FAILURE', 'error': 'Run failed.'})
        return Response({'state': 'SUCCESS', 'result': res.result})



#  AI Code Review 
class CodeReviewAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = 'ai'

    def post(self, request):
        profile = get_or_create_profile(request.user)

        code = request.data.get('code')
        problem_id = request.data.get('problem_id')
        error_msg = request.data.get(
            'error_message', 'No specific error, just logical review.')

        if not isinstance(code, str) or not code or len(code) > MAX_CODE_LENGTH or not problem_id:
            return Response(
                {'error': 'Code and Problem ID are required, and code must be under maximum length accepted.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            problem = Problem.objects.published().get(id=problem_id)
        except (Problem.DoesNotExist, ValueError, TypeError):
            return Response({'error': 'Problem not found.'}, status=status.HTTP_404_NOT_FOUND)

        prompt = f"""
        You are an expert strict programming judge and mentor.
        Review the following code for the problem: "{problem.title}".
        Problem Description: {problem.description}

        User's Code:
        {code}

        User's Error/Context: {error_msg}

        Provide a very brief hint or point out the logical flaw/syntax error.
        DO NOT provide the full correct code. Give them a nudge in the right direction.
        """

        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            return Response({'error': 'Hints are unavailable.'}, status=503)
        today = timezone.localdate()
        quota = UserProfile.objects.filter(pk=profile.pk)
        quota = quota.filter(quota_day=today)
        if not quota.filter(ai_debugs_remaining__gt=0).update(ai_debugs_remaining=F('ai_debugs_remaining') - 1):
            return Response({'error': 'Daily hint allowance exhausted.'}, status=403)
        try:
            with genai_client.Client(api_key=api_key, http_options=genai_types.HttpOptions(timeout=30000)) as client:
                response = client.models.generate_content(
                    model=os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite'), contents=prompt)
                hint = response.text
                if not hint:
                    raise ValueError('Empty hint')
        except Exception:
            quota.update(ai_debugs_remaining=F('ai_debugs_remaining') + 1)
            return Response({'error': 'Hints are temporarily unavailable.'}, status=503)
        profile.refresh_from_db()
        return Response({'review': hint, 'debugs_remaining': profile.ai_debugs_remaining})
