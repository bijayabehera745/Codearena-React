"""
Re-verify problems in the Docker sandbox and set verification_status.

Runs each signature problem's canonical reference solution against its stored
test cases inside the sandbox. Pass -> `verified`; fail -> `needs_review` with the
reason recorded (quarantined, never deleted). By default only checks problems that
have a signature and aren't already verified; pass --all to re-check everything.
"""
from django.core.management.base import BaseCommand, CommandError
from judge.models import Problem
from judge.verify import verify_problem


class Command(BaseCommand):
    help = 'Verify problems in the sandbox and set verification_status.'

    def add_arguments(self, parser):
        parser.add_argument('--all', action='store_true',
                            help='Re-verify every problem with a signature, not just unverified ones.')
        parser.add_argument('--slug', help='Verify only this slug.')

    def handle(self, *args, **opts):
        qs = Problem.objects.exclude(signature__isnull=True)
        if opts.get('slug'):
            qs = qs.filter(slug=opts['slug'])
        elif not opts['all']:
            qs = qs.exclude(verification_status='verified')

        ok = fail = 0
        for problem in qs.iterator():
            passed, reason = verify_problem(problem)
            problem.verification_status = 'verified' if passed else 'needs_review'
            problem.review_reason = '' if passed else reason
            problem.save(update_fields=['verification_status', 'review_reason'])
            if passed:
                ok += 1
                self.stdout.write(self.style.SUCCESS(f'  verified   {problem.slug}: {reason}'))
            else:
                fail += 1
                self.stdout.write(self.style.WARNING(f'  quarantine {problem.slug}: {reason}'))

        if fail:
            raise CommandError(f'Verified {ok} problems, {fail} need review.')
        self.stdout.write(self.style.SUCCESS(f'Done. verified={ok} needs_review={fail}'))
