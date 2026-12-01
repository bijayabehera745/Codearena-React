"""
Load the curated verified-core seed into the database.

Idempotent (keyed by slug). For each seed problem it writes the Problem (with
signature + generated per-language editor templates), its test cases (input as
JSON, the reference-verified expected output, sample/hidden flags), and the
canonical Python reference solution. Seed problems are already locally verified,
so they are marked `verified`; run `verify_problems` to re-confirm in the sandbox.
"""
import json
from django.core.management.base import BaseCommand
from django.db import transaction

from judge import signatures as S
from judge.models import Problem, TestCases, ReferenceSolution
from seed.catalog import all_problems

LANGUAGES = ('python', 'cpp', 'java')


class Command(BaseCommand):
    help = 'Load the curated verified-core seed problems into the database.'

    def add_arguments(self, parser):
        parser.add_argument('--flush-cases', action='store_true',
                            help='Delete existing test cases for a seed problem before reloading.')

    @transaction.atomic
    def handle(self, *args, **opts):
        loaded = 0
        for p in all_problems():
            sig = p['signature']
            S.validate(sig)  # fail loudly rather than seed an unjudgeable problem
            templates = {lang: S.stub(sig, lang) for lang in LANGUAGES}

            problem, _ = Problem.objects.update_or_create(
                slug=p['slug'],
                defaults=dict(
                    title=p['title'],
                    description=p['description'],
                    difficulty=p['difficulty'],
                    related_topics=p.get('topics', []),
                    signature=sig,
                    templates=templates,
                    boilerplate_code=templates['python'],
                    verification_status='verified',
                    review_reason='',
                ),
            )

            if opts['flush_cases']:
                problem.test_cases.all().delete()

            for t in p['tests']:
                TestCases.objects.update_or_create(
                    problem=problem,
                    input_data=S.encode_stdin(t['input']),
                    defaults=dict(
                        expected_output=S.canonical(json.dumps(t['output'])),
                        is_sample=t.get('sample', False),
                        is_hidden=not t.get('sample', False),
                    ),
                )

            ReferenceSolution.objects.update_or_create(
                problem=problem, language='python',
                defaults=dict(code=p['reference'], is_canonical=True),
            )
            loaded += 1
            self.stdout.write(f'  seeded {p["slug"]} ({problem.test_cases.count()} cases)')

        self.stdout.write(self.style.SUCCESS(f'Loaded {loaded} verified-core problems.'))
