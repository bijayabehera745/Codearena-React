"""
Curated verified-core problems (Blind 75, batch 1).

Each entry: slug, title, difficulty (E/M/H), topics, description (Markdown),
signature (see judge/signatures.py), reference (correct Python solution — the
source of truth for expected outputs), and tests (input args + asserted output,
`sample` = shown to the user).

The verifier (seed/verify_local.py) runs the reference against every test and
confirms it matches `output`, and that the C++/Java drivers compile for the
signature. Only problems that pass are admitted to the live catalog.
"""

PROBLEMS = [
    {
        "slug": "two-sum", "title": "Two Sum", "difficulty": "E",
        "topics": ["Array", "Hash Table"],
        "description": (
            "Given an array of integers `nums` and an integer `target`, return the "
            "indices of the two numbers that add up to `target`.\n\n"
            "You may assume each input has **exactly one** solution, and you may not "
            "use the same element twice. Return the answer in any order.\n\n"
            "**Example**\n\n```\nInput: nums = [2,7,11,15], target = 9\nOutput: [0,1]\n```"
        ),
        "signature": {"function": "twoSum", "comparison": "unordered_int_array",
                       "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}],
                       "returns": "int[]"},
        "reference": '''\
class Solution:
    def twoSum(self, nums, target):
        seen = {}
        for i, n in enumerate(nums):
            if target - n in seen:
                return [seen[target - n], i]
            seen[n] = i
        return []
''',
        "tests": [
            {"input": [[2, 7, 11, 15], 9], "output": [0, 1], "sample": True},
            {"input": [[3, 2, 4], 6], "output": [1, 2], "sample": True},
            {"input": [[3, 3], 6], "output": [0, 1], "sample": False},
        ],
    },
    {
        "slug": "best-time-to-buy-and-sell-stock", "title": "Best Time to Buy and Sell Stock",
        "difficulty": "E", "topics": ["Array", "Dynamic Programming"],
        "description": (
            "You are given an array `prices` where `prices[i]` is the price of a stock "
            "on day `i`. Maximize profit by choosing one day to buy and a later day to "
            "sell. Return the maximum profit, or `0` if none is possible.\n\n"
            "**Example**\n\n```\nInput: prices = [7,1,5,3,6,4]\nOutput: 5\n```"
        ),
        "signature": {"function": "maxProfit",
                       "params": [{"name": "prices", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def maxProfit(self, prices):
        best = 0
        lo = float('inf')
        for p in prices:
            lo = min(lo, p)
            best = max(best, p - lo)
        return best
''',
        "tests": [
            {"input": [[7, 1, 5, 3, 6, 4]], "output": 5, "sample": True},
            {"input": [[7, 6, 4, 3, 1]], "output": 0, "sample": True},
            {"input": [[1]], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "contains-duplicate", "title": "Contains Duplicate", "difficulty": "E",
        "topics": ["Array", "Hash Table"],
        "description": (
            "Given an integer array `nums`, return `true` if any value appears at least "
            "twice, and `false` if every element is distinct.\n\n"
            "**Example**\n\n```\nInput: nums = [1,2,3,1]\nOutput: true\n```"
        ),
        "signature": {"function": "containsDuplicate",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "bool"},
        "reference": '''\
class Solution:
    def containsDuplicate(self, nums):
        return len(set(nums)) != len(nums)
''',
        "tests": [
            {"input": [[1, 2, 3, 1]], "output": True, "sample": True},
            {"input": [[1, 2, 3, 4]], "output": False, "sample": True},
            {"input": [[1, 1, 1, 3, 3, 4, 3, 2, 4, 2]], "output": True, "sample": False},
        ],
    },
    {
        "slug": "product-of-array-except-self", "title": "Product of Array Except Self",
        "difficulty": "M", "topics": ["Array", "Prefix Sum"],
        "description": (
            "Given an integer array `nums`, return an array `answer` such that "
            "`answer[i]` equals the product of all elements of `nums` except `nums[i]`. "
            "Solve it without using division.\n\n"
            "**Example**\n\n```\nInput: nums = [1,2,3,4]\nOutput: [24,12,8,6]\n```"
        ),
        "signature": {"function": "productExceptSelf",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int[]"},
        "reference": '''\
class Solution:
    def productExceptSelf(self, nums):
        n = len(nums)
        res = [1] * n
        pre = 1
        for i in range(n):
            res[i] = pre
            pre *= nums[i]
        suf = 1
        for i in range(n - 1, -1, -1):
            res[i] *= suf
            suf *= nums[i]
        return res
''',
        "tests": [
            {"input": [[1, 2, 3, 4]], "output": [24, 12, 8, 6], "sample": True},
            {"input": [[-1, 1, 0, -3, 3]], "output": [0, 0, 9, 0, 0], "sample": True},
            {"input": [[0, 2, 0, 4]], "output": [0, 0, 0, 0], "sample": False},
        ],
    },
    {
        "slug": "maximum-subarray", "title": "Maximum Subarray", "difficulty": "M",
        "topics": ["Array", "Dynamic Programming", "Divide and Conquer"],
        "description": (
            "Given an integer array `nums`, find the contiguous non-empty subarray with "
            "the largest sum and return that sum.\n\n"
            "**Example**\n\n```\nInput: nums = [-2,1,-3,4,-1,2,1,-5,4]\nOutput: 6\n```"
        ),
        "signature": {"function": "maxSubArray",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def maxSubArray(self, nums):
        best = cur = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
''',
        "tests": [
            {"input": [[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "output": 6, "sample": True},
            {"input": [[1]], "output": 1, "sample": True},
            {"input": [[5, 4, -1, 7, 8]], "output": 23, "sample": False},
        ],
    },
    {
        "slug": "valid-anagram", "title": "Valid Anagram", "difficulty": "E",
        "topics": ["String", "Hash Table", "Sorting"],
        "description": (
            "Given two strings `s` and `t`, return `true` if `t` is an anagram of `s`.\n\n"
            "**Example**\n\n```\nInput: s = \"anagram\", t = \"nagaram\"\nOutput: true\n```"
        ),
        "signature": {"function": "isAnagram",
                       "params": [{"name": "s", "type": "string"}, {"name": "t", "type": "string"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def isAnagram(self, s, t):
        from collections import Counter
        return Counter(s) == Counter(t)
''',
        "tests": [
            {"input": ["anagram", "nagaram"], "output": True, "sample": True},
            {"input": ["rat", "car"], "output": False, "sample": True},
            {"input": ["aab", "abb"], "output": False, "sample": False},
        ],
    },
    {
        "slug": "valid-palindrome", "title": "Valid Palindrome", "difficulty": "E",
        "topics": ["String", "Two Pointers"],
        "description": (
            "A phrase is a palindrome if, after lowercasing and removing all non-"
            "alphanumeric characters, it reads the same forwards and backwards. Given a "
            "string `s`, return `true` if it is a palindrome.\n\n"
            "**Example**\n\n```\nInput: s = \"A man, a plan, a canal: Panama\"\nOutput: true\n```"
        ),
        "signature": {"function": "isPalindrome",
                       "params": [{"name": "s", "type": "string"}], "returns": "bool"},
        "reference": '''\
class Solution:
    def isPalindrome(self, s):
        t = [c.lower() for c in s if c.isalnum()]
        return t == t[::-1]
''',
        "tests": [
            {"input": ["A man, a plan, a canal: Panama"], "output": True, "sample": True},
            {"input": ["race a car"], "output": False, "sample": True},
            {"input": [" "], "output": True, "sample": False},
        ],
    },
    {
        "slug": "valid-parentheses", "title": "Valid Parentheses", "difficulty": "E",
        "topics": ["String", "Stack"],
        "description": (
            "Given a string `s` of just the characters `()[]{}`, determine if the input "
            "is valid: brackets must close in the correct order and match type.\n\n"
            "**Example**\n\n```\nInput: s = \"()[]{}\"\nOutput: true\n```"
        ),
        "signature": {"function": "isValid",
                       "params": [{"name": "s", "type": "string"}], "returns": "bool"},
        "reference": '''\
class Solution:
    def isValid(self, s):
        pairs = {')': '(', ']': '[', '}': '{'}
        st = []
        for c in s:
            if c in pairs:
                if not st or st.pop() != pairs[c]:
                    return False
            else:
                st.append(c)
        return not st
''',
        "tests": [
            {"input": ["()"], "output": True, "sample": True},
            {"input": ["()[]{}"], "output": True, "sample": True},
            {"input": ["(]"], "output": False, "sample": False},
        ],
    },
    {
        "slug": "merge-two-sorted-lists", "title": "Merge Two Sorted Lists", "difficulty": "E",
        "topics": ["Linked List", "Recursion"],
        "description": (
            "Merge two sorted linked lists `list1` and `list2` into one sorted list and "
            "return its head. Lists are given as level-order arrays of node values.\n\n"
            "**Example**\n\n```\nInput: list1 = [1,2,4], list2 = [1,3,4]\nOutput: [1,1,2,3,4,4]\n```"
        ),
        "signature": {"function": "mergeTwoLists",
                       "params": [{"name": "list1", "type": "ListNode"}, {"name": "list2", "type": "ListNode"}],
                       "returns": "ListNode"},
        "reference": '''\
class Solution:
    def mergeTwoLists(self, list1, list2):
        dummy = ListNode(0)
        cur = dummy
        while list1 and list2:
            if list1.val <= list2.val:
                cur.next = list1; list1 = list1.next
            else:
                cur.next = list2; list2 = list2.next
            cur = cur.next
        cur.next = list1 or list2
        return dummy.next
''',
        "tests": [
            {"input": [[1, 2, 4], [1, 3, 4]], "output": [1, 1, 2, 3, 4, 4], "sample": True},
            {"input": [[], []], "output": [], "sample": True},
            {"input": [[], [0]], "output": [0], "sample": False},
        ],
    },
    {
        "slug": "invert-binary-tree", "title": "Invert Binary Tree", "difficulty": "E",
        "topics": ["Tree", "DFS", "BFS", "Binary Tree"],
        "description": (
            "Given the `root` of a binary tree (level-order array, `null` for missing "
            "nodes), invert it and return its root.\n\n"
            "**Example**\n\n```\nInput: root = [4,2,7,1,3,6,9]\nOutput: [4,7,2,9,6,3,1]\n```"
        ),
        "signature": {"function": "invertTree",
                       "params": [{"name": "root", "type": "TreeNode"}], "returns": "TreeNode"},
        "reference": '''\
class Solution:
    def invertTree(self, root):
        if not root:
            return None
        root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
        return root
''',
        "tests": [
            {"input": [[4, 2, 7, 1, 3, 6, 9]], "output": [4, 7, 2, 9, 6, 3, 1], "sample": True},
            {"input": [[2, 1, 3]], "output": [2, 3, 1], "sample": True},
            {"input": [[]], "output": [], "sample": False},
        ],
    },
    {
        "slug": "maximum-depth-of-binary-tree", "title": "Maximum Depth of Binary Tree",
        "difficulty": "E", "topics": ["Tree", "DFS", "BFS", "Binary Tree"],
        "description": (
            "Given the `root` of a binary tree, return its maximum depth: the number of "
            "nodes along the longest path from the root down to the farthest leaf.\n\n"
            "**Example**\n\n```\nInput: root = [3,9,20,null,null,15,7]\nOutput: 3\n```"
        ),
        "signature": {"function": "maxDepth",
                       "params": [{"name": "root", "type": "TreeNode"}], "returns": "int"},
        "reference": '''\
class Solution:
    def maxDepth(self, root):
        if not root:
            return 0
        return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))
''',
        "tests": [
            {"input": [[3, 9, 20, None, None, 15, 7]], "output": 3, "sample": True},
            {"input": [[1, None, 2]], "output": 2, "sample": True},
            {"input": [[]], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "number-of-islands", "title": "Number of Islands", "difficulty": "M",
        "topics": ["Array", "DFS", "BFS", "Union Find", "Matrix"],
        "description": (
            "Given a `grid` of `'1'` (land) and `'0'` (water), return the number of "
            "islands. An island is surrounded by water and formed by connecting adjacent "
            "land horizontally or vertically. Each grid row is given as a string.\n\n"
            "**Example**\n\n```\nInput: grid = [\"11110\",\"11010\",\"11000\",\"00000\"]\nOutput: 1\n```"
        ),
        "signature": {"function": "numIslands",
                       "params": [{"name": "grid", "type": "string[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def numIslands(self, grid):
        if not grid:
            return 0
        rows, cols = len(grid), len(grid[0])
        g = [list(r) for r in grid]
        count = 0
        def sink(r, c):
            if r < 0 or c < 0 or r >= rows or c >= cols or g[r][c] != '1':
                return
            g[r][c] = '0'
            sink(r + 1, c); sink(r - 1, c); sink(r, c + 1); sink(r, c - 1)
        for r in range(rows):
            for c in range(cols):
                if g[r][c] == '1':
                    count += 1
                    sink(r, c)
        return count
''',
        "tests": [
            {"input": [["11110", "11010", "11000", "00000"]], "output": 1, "sample": True},
            {"input": [["11000", "11000", "00100", "00011"]], "output": 3, "sample": True},
            {"input": [["10", "01"]], "output": 2, "sample": False},
        ],
    },
]
