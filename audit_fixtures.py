import json
from collections import Counter

with open('problem_fixtures.json', encoding='utf-8', errors='replace') as f:
    problems = json.load(f)
with open('testcases_fixture.json', encoding='utf-8', errors='replace') as f:
    cases = json.load(f)

print('Total problems:', len(problems))
print('Total test cases:', len(cases))

# Input type distribution
typecounts = Counter(p['fields']['input_type'] for p in problems)
print('\nInput type distribution:')
for k, v in typecounts.most_common():
    print('  %-20s %d' % (k, v))

# Problems with no test cases at all
pks_with_cases = set(c['fields']['problem'] for c in cases)
pks_all = set(p['pk'] for p in problems)
no_cases = pks_all - pks_with_cases
print(f'\nProblems with 0 test cases: {len(no_cases)}')

# Problems with only visible test cases (no hidden)
from collections import defaultdict
hidden_by_problem = defaultdict(int)
visible_by_problem = defaultdict(int)
for c in cases:
    pid = c['fields']['problem']
    if c['fields']['is_hidden']:
        hidden_by_problem[pid] += 1
    else:
        visible_by_problem[pid] += 1
no_hidden = [pk for pk in pks_all if pk in pks_with_cases and hidden_by_problem[pk] == 0]
print(f'Problems with 0 hidden cases: {len(no_hidden)}')
only_one_case = [pk for pk in pks_all if (hidden_by_problem[pk] + visible_by_problem[pk]) == 1]
print(f'Problems with only 1 test case: {len(only_one_case)}')

# Template anomalies: wrong return type
bad_templates = []
for p in problems:
    f = p['fields']
    it = f['input_type']
    for lang, tmpl in (f.get('templates') or {}).items():
        # Numeric-result input types should NOT return str
        if '-> str' in tmpl and it in ('array_int', 'int', 'two_ints', 'array_target', 'two_arrays'):
            bad_templates.append((p['pk'], f['title'], lang, it))
        # String input types should NOT return int in signature when answer is a string
        # (less common, skip for now)
print(f'\nTemplates with wrong return type (-> str on numeric problem): {len(bad_templates)}')
if bad_templates:
    for item in bad_templates[:8]:
        print('  pk=%-4d  type=%-15s  lang=%-6s  title=%s' % item)

# Difficulty distribution
diffcounts = Counter(p['fields']['difficulty'] for p in problems)
print('\nDifficulty distribution:')
for k, v in sorted(diffcounts.items()):
    print('  %s: %d' % (k, v))

# Acceptance rate sanity
acc = [p['fields']['acceptance_rate'] for p in problems]
print('\nAcceptance rate stats:')
print('  min=%.1f  max=%.1f  avg=%.1f' % (min(acc), max(acc), sum(acc)/len(acc)))

# FAANG tag count
faang = sum(1 for p in problems if p['fields']['asked_by_faang'])
print(f'\nasked_by_faang=true: {faang} / {len(problems)}')

# Premium count
prem = sum(1 for p in problems if p['fields']['is_premium'])
print(f'is_premium=true: {prem} / {len(problems)}')

# Sample test case counts
print('\nTest cases per problem distribution:')
counts = Counter(hidden_by_problem[pk] + visible_by_problem[pk] for pk in pks_all)
for k in sorted(counts):
    print('  %d cases: %d problems' % (k, counts[k]))

# Avg cases per problem
all_counts = [hidden_by_problem[pk] + visible_by_problem[pk] for pk in pks_all]
print('Average cases/problem: %.2f' % (sum(all_counts)/len(all_counts)))
