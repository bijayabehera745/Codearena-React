"""Check a canonical Python solution using the same sandbox and comparator as submissions."""
from types import SimpleNamespace

from . import signatures
from .tasks import _evaluate_signature


def verify_problem(problem):
    sig = problem.signature
    if not sig:
        return False, 'no signature'
    reference = problem.reference_solutions.filter(language='python', is_canonical=True).first()
    if not reference:
        return False, 'no canonical Python reference solution'
    try:
        signatures.validate(sig)
    except ValueError as exc:
        return False, str(exc)
    cases = list(problem.test_cases.order_by('pk'))
    if not cases:
        return False, 'no test cases'
    verdict, _, detail = _evaluate_signature(
        SimpleNamespace(language='python', code=reference.code), problem, cases)
    if verdict == 'A':
        return True, f'{len(cases)} cases verified in sandbox'
    case = detail.get('case', 'unknown')
    return False, f'Reference returned {verdict} on case {case}'
