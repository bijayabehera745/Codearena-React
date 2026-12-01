import json

# Manually verify outputs for each problem

checks = []

# [1] Sum of Two Integers
checks += [("1-a", 5+10 == 15), ("1-b", -3+7 == 4), ("1-c", 0+0 == 0), ("1-d", -100+-200 == -300)]

# [2] Climbing Stairs (Fibonacci-like: f(n) = f(n-1) + f(n-2), f(1)=1, f(2)=2)
def climb(n):
    if n <= 2: return n
    a, b = 1, 2
    for _ in range(n - 2):
        a, b = b, a + b
    return b
checks += [("2-n2", climb(2)==2), ("2-n3", climb(3)==3), ("2-n1", climb(1)==1),
           ("2-n10", climb(10)==89), ("2-n45", climb(45)==1836311903)]

# [3] Maximum Subarray (Kadane's)
def max_sub(nums):
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best
checks += [("3-a", max_sub([-2,1,-3,4,-1,2,1,-5,4])==6),
           ("3-b", max_sub([1])==1),
           ("3-c", max_sub([5,4,-1,7,8])==23),
           ("3-d", max_sub([-1,-2,-3,-4])==-1),
           ("3-e", max_sub([1,2,3,4,5])==15)]

# [4] Two Sum
def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target-n], i]
        seen[n] = i
    return []
checks += [("4-a", two_sum([2,7,11,15],9)==[0,1]),
           ("4-b", two_sum([3,2,4],6)==[1,2]),
           ("4-c", two_sum([3,3],6)==[0,1]),
           ("4-d", two_sum([-1,-2,-3,-4,-5],-8)==[2,4]),
           ("4-e", two_sum([0,4,3,0],0)==[0,3])]

# [5] Intersection count
def inter(a, b):
    return len(set(a) & set(b))
checks += [("5-a", inter([1,2,2,1],[2,2])==1),
           ("5-b", inter([4,9,5],[9,4,9,8,4])==2),
           ("5-c", inter([1,2,3],[4,5,6])==0),
           ("5-d", inter([1,2,3],[1,2,3])==3),
           ("5-e", inter([1000],[1000])==1)]

# [6] Valid Palindrome (alphanumeric only, case-insensitive)
def is_pal(s):
    s = ''.join(c.lower() for c in s if c.isalnum())
    return 1 if s == s[::-1] else 0
checks += [("6-a", is_pal("racecar")==1),
           ("6-b", is_pal("hello")==0),
           ("6-c", is_pal("madam")==1),
           ("6-d", is_pal("a")==1),
           ("6-e", is_pal("ab")==0)]

# [7] Valid Anagram
def is_anagram(s, t):
    from collections import Counter
    return 1 if Counter(s) == Counter(t) else 0
checks += [("7-a", is_anagram("anagram","nagaram")==1),
           ("7-b", is_anagram("rat","car")==0),
           ("7-c", is_anagram("listen","silent")==1),
           ("7-d", is_anagram("a","ab")==0),
           ("7-e", is_anagram("ab","ba")==1)]

# [8] Search 2D Matrix — target is last element of last row
def search_matrix(flat_matrix_rows):
    matrix = [list(r) for r in flat_matrix_rows]
    target = matrix[-1].pop()
    rows, cols = len(matrix), len(matrix[0]) if matrix else 0
    lo, hi = 0, rows * cols - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        val = matrix[mid // cols][mid % cols]
        if val == target: return 1
        elif val < target: lo = mid + 1
        else: hi = mid - 1
    return 0
checks += [
    ("8-a", search_matrix([[1,3,5,7],[10,11,16,20],[23,30,34,3]])==1),
    ("8-b", search_matrix([[1,3,5,7],[10,11,16,20],[23,30,34,13]])==0),
    ("8-c", search_matrix([[1,1]])==1),   # 1x2: matrix=[[1]], target=1
    ("8-d", search_matrix([[1,2]])==0),   # 1x2: matrix=[[1]], target=2
    ("8-e", search_matrix([[1,3,5],[7,9,11],[13,15,17,15]])==1),  # target=15
]

# [9] Reverse linked list output
def rev_list(vals):
    return vals[::-1]
checks += [("9-a", rev_list([1,2,3,4,5])==[5,4,3,2,1]),
           ("9-b", rev_list([1,2])==[2,1]),
           ("9-c", rev_list([1])==[1]),
           ("9-d", rev_list([5,4,3,2,1])==[1,2,3,4,5]),
           ("9-e", rev_list([1,2,3])==[3,2,1])]

# [10] Max depth of binary tree
def build_tree(vals):
    if not vals or vals[0] == -1: return None
    from collections import deque
    class N:
        def __init__(self,v): self.val=v; self.left=self.right=None
    root = N(vals[0]); q = deque([root]); i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] != -1:
            node.left = N(vals[i]); q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] != -1:
            node.right = N(vals[i]); q.append(node.right)
        i += 1
    return root

def max_depth(root):
    if not root: return 0
    return 1 + max(max_depth(root.left), max_depth(root.right))

checks += [
    ("10-a", max_depth(build_tree([3,9,20,-1,-1,15,7]))==3),
    ("10-b", max_depth(build_tree([1,-1,2]))==2),
    ("10-c", max_depth(build_tree([0]))==1),
    ("10-d", max_depth(build_tree([1,2,3,4,5,-1,-1,8]))==4),
]

# [11] Connected components
def cc(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v); adj[v].append(u)
    vis = [False]*n; count = 0
    def dfs(x):
        vis[x] = True
        for nb in adj[x]:
            if not vis[nb]: dfs(nb)
    for i in range(n):
        if not vis[i]: dfs(i); count += 1
    return count
checks += [
    ("11-a", cc(5,[(0,1),(1,2),(3,4)])==2),
    ("11-b", cc(5,[(0,1),(1,2),(2,3),(3,4)])==1),
    ("11-c", cc(4,[])==4),
    ("11-d", cc(1,[])==1),
    ("11-e", cc(6,[(0,1),(2,3),(4,5),(0,2)])==2),
]

# Report
failed = [(name, result) for name, result in checks if not result]
print("Total checks:", len(checks))
if failed:
    print("FAILED:", [n for n, _ in failed])
else:
    print("All checks PASSED!")
