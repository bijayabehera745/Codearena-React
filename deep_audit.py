"""
Deep audit of problem_fixtures.json.
Identifies every category of anomaly so the fix script can handle them precisely.
"""
import json
from collections import defaultdict, Counter

with open('problem_fixtures.json', encoding='utf-8', errors='replace') as f:
    problems = json.load(f)
with open('testcases_fixture.json', encoding='utf-8', errors='replace') as f:
    cases = json.load(f)

cases_by_problem = defaultdict(list)
for c in cases:
    cases_by_problem[c['fields']['problem']].append(c)

# ── 1. input_type vs. problem topic mismatch ──────────────────────────────────
# The dataset came from LeetCode, so many "real" linked-list / tree problems
# have been incorrectly labelled as array_int, string, etc.
# We detect these by scanning related_topics + title keywords.
LINKED_LIST_SIGNALS = ['linked list', 'listnode', 'add two numbers', 'remove nth node',
                       'merge two sorted lists', 'merge k sorted', 'reverse linked',
                       'intersection of two linked', 'palindrome linked', 'lru cache',
                       'copy list', 'rotate list', 'reorder list', 'partition list',
                       'flatten a multilevel', 'linked']
TREE_SIGNALS        = ['tree', 'treenode', 'binary tree', 'bst', 'inorder', 'preorder',
                       'postorder', 'level order', 'serialize', 'deserialize', 'lowest common',
                       'path sum', 'construct binary', 'balanced', 'symmetric tree',
                       'same tree', 'count nodes', 'flatten binary', 'right side view',
                       'populating next right', 'sum root', 'kth smallest', 'recover bst']
GRAPH_SIGNALS       = ['graph', 'number of islands', 'clone graph', 'course schedule',
                       'alien dictionary', 'topological', 'word ladder', 'surrounded regions',
                       'pacific atlantic', 'minimum spanning', 'dijkstra', 'dfs', 'bfs',
                       'breadth-first', 'depth-first', 'connected component']
MATRIX_SIGNALS      = ['matrix', 'grid', 'rotate image', 'spiral matrix', 'set matrix',
                       'word search', 'maximal square', 'sudoku', 'game of life',
                       'number of islands', '01 matrix', 'unique paths ii']

def has_signal(title, topics, signals):
    t = title.lower()
    tp = ' '.join(topics).lower()
    return any(s in t or s in tp for s in signals)

mismatch_linked = []
mismatch_tree   = []
mismatch_graph  = []
mismatch_matrix = []

for p in problems:
    f = p['fields']
    it = f['input_type']
    title  = f['title']
    topics = f.get('related_topics') or []

    if has_signal(title, topics, LINKED_LIST_SIGNALS) and it not in ('linked_list',):
        mismatch_linked.append((p['pk'], title, it))

    if has_signal(title, topics, TREE_SIGNALS) and it not in ('tree',):
        mismatch_tree.append((p['pk'], title, it))

    if has_signal(title, topics, GRAPH_SIGNALS) and it not in ('graph',):
        mismatch_graph.append((p['pk'], title, it))

    if has_signal(title, topics, MATRIX_SIGNALS) and it not in ('matrix',):
        mismatch_matrix.append((p['pk'], title, it))

print('=== INPUT TYPE MISMATCHES ===')
print(f'Should be linked_list  (currently not): {len(mismatch_linked)}')
for pk, t, it in mismatch_linked[:8]: print('  pk=%-5d  was=%-15s  title=%s' % (pk, it, t))
print()
print(f'Should be tree         (currently not): {len(mismatch_tree)}')
for pk, t, it in mismatch_tree[:8]:   print('  pk=%-5d  was=%-15s  title=%s' % (pk, it, t))
print()
print(f'Should be graph        (currently not): {len(mismatch_graph)}')
for pk, t, it in mismatch_graph[:8]:  print('  pk=%-5d  was=%-15s  title=%s' % (pk, it, t))
print()
print(f'Should be matrix       (currently not): {len(mismatch_matrix)}')
for pk, t, it in mismatch_matrix[:8]: print('  pk=%-5d  was=%-15s  title=%s' % (pk, it, t))
print()

# ── 2. Template return-type issues ────────────────────────────────────────────
print('=== TEMPLATE RETURN TYPE ISSUES ===')
bad_tmpl = []
for p in problems:
    f = p['fields']
    it = f['input_type']
    for lang, tmpl in (f.get('templates') or {}).items():
        if '-> str' in tmpl and it in ('array_int','int','two_ints','array_target','two_arrays'):
            bad_tmpl.append((p['pk'], f['title'], lang, it))
print(f'Wrong return type (-> str on numeric input_type): {len(bad_tmpl)}')
print()

# ── 3. Test case format issues ────────────────────────────────────────────────
print('=== TEST CASE FORMAT ISSUES ===')
# array_target / two_arrays must use | separator
needs_pipe = []
for p in problems:
    it = p['fields']['input_type']
    if it not in ('array_target', 'two_arrays'):
        continue
    for c in cases_by_problem[p['pk']]:
        inp = c['fields']['input_data']
        if '|' not in inp:
            needs_pipe.append((p['pk'], p['fields']['title'], it, inp[:40]))

print(f'array_target/two_arrays cases missing | separator: {len(needs_pipe)}')
for item in needs_pipe[:6]:
    print('  pk=%-5d  type=%-15s  input="%s"  title=%s' % item)
print()

# graph cases require the "n e" first line format
graph_bad = []
for p in problems:
    if p['fields']['input_type'] != 'graph':
        continue
    for c in cases_by_problem[p['pk']]:
        inp = c['fields']['input_data']
        lines = inp.strip().splitlines()
        if len(lines) < 1 or len(lines[0].split()) != 2:
            graph_bad.append((p['pk'], p['fields']['title'], inp[:40]))
print(f'graph cases with malformed header: {len(graph_bad)}')
print()

# ── 4. Description format issues (backtick math) ──────────────────────────────
import re
print('=== DESCRIPTION ANOMALIES ===')
ugly_constraints = 0
for p in problems:
    desc = p['fields']['description']
    # Backtick math like `2 < nums.length < 103` (no ^ for exponent)
    if re.search(r'`\d+ <=? \w+', desc) and '10^' not in desc:
        ugly_constraints += 1
print(f'Descriptions with raw-text constraints (no ^ exponent notation): {ugly_constraints}')

# Summary of what the fix script must handle
print()
print('=== FIX SCRIPT TASK SUMMARY ===')
total_fixable = len(mismatch_linked) + len(mismatch_tree) + len(mismatch_graph) + len(mismatch_matrix) + len(bad_tmpl) + len(needs_pipe)
print(f'1. input_type corrections (linked+tree+graph+matrix): {len(mismatch_linked)+len(mismatch_tree)+len(mismatch_graph)+len(mismatch_matrix)}')
print(f'2. Template return-type fixes:                         {len(bad_tmpl)}')
print(f'3. Test case | separator fixes:                        {len(needs_pipe)}')
print(f'4. Problems needing new/corrected templates:           assessed per input_type reassignment')
print(f'')
print(f'Total problems:             {len(problems)}')
print(f'Total test cases:           {len(cases)}')
print(f'Fixable without AI/LLM:     {total_fixable}')
print(f'Needs curator decision:      input_type on ~{len(mismatch_linked)+len(mismatch_tree)+len(mismatch_graph)+len(mismatch_matrix)} problems')
print()
print('Strategy: pure deterministic Python script, no LLM calls, O(n) time.')
