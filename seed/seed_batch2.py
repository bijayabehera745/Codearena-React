"""
Curated verified-core problems (Blind 75, batch 2).

Remaining Blind 75 entries expressible with the engine's supported types
(int, long, bool, string, int[], string[], int[][], ListNode, TreeNode) as a
single pure function. Design/class problems and unsupported-type problems are
deferred (see the module note at the bottom).

Each entry mirrors seed/seed_data.py: slug, title, difficulty (E/M/H), topics,
description (Markdown), signature (see judge/signatures.py), reference (correct
Python solution — the source of truth for expected outputs), and tests (input
args + asserted output, `sample` = shown to the user).

For results whose order is not intrinsically fixed, the reference produces a
deterministic (sorted) order and the tests assert exactly that.
"""

PROBLEMS = [
    # ── Array ────────────────────────────────────────────────────────────────
    {
        "slug": "maximum-product-subarray", "title": "Maximum Product Subarray",
        "difficulty": "M", "topics": ["Array", "Dynamic Programming"],
        "description": (
            "Given an integer array `nums`, find a contiguous non-empty subarray with "
            "the largest product and return that product.\n\n"
            "**Example**\n\n```\nInput: nums = [2,3,-2,4]\nOutput: 6\n```"
        ),
        "signature": {"function": "maxProduct",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def maxProduct(self, nums):
        res = curmax = curmin = nums[0]
        for x in nums[1:]:
            cands = (x, curmax * x, curmin * x)
            curmax, curmin = max(cands), min(cands)
            res = max(res, curmax)
        return res
''',
        "tests": [
            {"input": [[2, 3, -2, 4]], "output": 6, "sample": True},
            {"input": [[-2, 0, -1]], "output": 0, "sample": True},
            {"input": [[-2, 3, -4]], "output": 24, "sample": False},
        ],
    },
    {
        "slug": "find-minimum-in-rotated-sorted-array",
        "title": "Find Minimum in Rotated Sorted Array", "difficulty": "M",
        "topics": ["Array", "Binary Search"],
        "description": (
            "A sorted array of distinct integers was rotated at some pivot. Given the "
            "resulting array `nums`, return the minimum element in O(log n) time.\n\n"
            "**Example**\n\n```\nInput: nums = [3,4,5,1,2]\nOutput: 1\n```"
        ),
        "signature": {"function": "findMin",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def findMin(self, nums):
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]
''',
        "tests": [
            {"input": [[3, 4, 5, 1, 2]], "output": 1, "sample": True},
            {"input": [[4, 5, 6, 7, 0, 1, 2]], "output": 0, "sample": True},
            {"input": [[11, 13, 15, 17]], "output": 11, "sample": False},
        ],
    },
    {
        "slug": "search-in-rotated-sorted-array",
        "title": "Search in Rotated Sorted Array", "difficulty": "M",
        "topics": ["Array", "Binary Search"],
        "description": (
            "Given a rotated sorted array of distinct integers `nums` and a `target`, "
            "return the index of `target`, or `-1` if it is absent. O(log n) time.\n\n"
            "**Example**\n\n```\nInput: nums = [4,5,6,7,0,1,2], target = 0\nOutput: 4\n```"
        ),
        "signature": {"function": "search",
                       "params": [{"name": "nums", "type": "int[]"}, {"name": "target", "type": "int"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def search(self, nums, target):
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
''',
        "tests": [
            {"input": [[4, 5, 6, 7, 0, 1, 2], 0], "output": 4, "sample": True},
            {"input": [[4, 5, 6, 7, 0, 1, 2], 3], "output": -1, "sample": True},
            {"input": [[1], 0], "output": -1, "sample": False},
        ],
    },
    {
        "slug": "3sum", "title": "3Sum", "difficulty": "M",
        "topics": ["Array", "Two Pointers", "Sorting"],
        "description": (
            "Given an integer array `nums`, return all unique triplets "
            "`[nums[i], nums[j], nums[k]]` with distinct indices that sum to `0`. "
            "Each triplet is sorted ascending and the list of triplets is sorted.\n\n"
            "**Example**\n\n```\nInput: nums = [-1,0,1,2,-1,-4]\nOutput: [[-1,-1,2],[-1,0,1]]\n```"
        ),
        "signature": {"function": "threeSum",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int[][]"},
        "reference": '''\
class Solution:
    def threeSum(self, nums):
        nums.sort()
        res = []
        n = len(nums)
        for i in range(n):
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            l, r = i + 1, n - 1
            while l < r:
                s = nums[i] + nums[l] + nums[r]
                if s < 0:
                    l += 1
                elif s > 0:
                    r -= 1
                else:
                    res.append([nums[i], nums[l], nums[r]])
                    l += 1
                    r -= 1
                    while l < r and nums[l] == nums[l - 1]:
                        l += 1
                    while l < r and nums[r] == nums[r + 1]:
                        r -= 1
        return res
''',
        "tests": [
            {"input": [[-1, 0, 1, 2, -1, -4]], "output": [[-1, -1, 2], [-1, 0, 1]], "sample": True},
            {"input": [[0, 1, 1]], "output": [], "sample": True},
            {"input": [[0, 0, 0]], "output": [[0, 0, 0]], "sample": False},
        ],
    },
    {
        "slug": "container-with-most-water", "title": "Container With Most Water",
        "difficulty": "M", "topics": ["Array", "Two Pointers", "Greedy"],
        "description": (
            "Given `height`, where `height[i]` is a vertical line at position `i`, find "
            "two lines that with the x-axis form a container holding the most water. "
            "Return the maximum area.\n\n"
            "**Example**\n\n```\nInput: height = [1,8,6,2,5,4,8,3,7]\nOutput: 49\n```"
        ),
        "signature": {"function": "maxArea",
                       "params": [{"name": "height", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def maxArea(self, height):
        l, r = 0, len(height) - 1
        best = 0
        while l < r:
            best = max(best, (r - l) * min(height[l], height[r]))
            if height[l] < height[r]:
                l += 1
            else:
                r -= 1
        return best
''',
        "tests": [
            {"input": [[1, 8, 6, 2, 5, 4, 8, 3, 7]], "output": 49, "sample": True},
            {"input": [[1, 1]], "output": 1, "sample": True},
            {"input": [[4, 1, 1, 4]], "output": 12, "sample": False},
        ],
    },

    # ── Binary ───────────────────────────────────────────────────────────────
    {
        "slug": "sum-of-two-integers", "title": "Sum of Two Integers", "difficulty": "M",
        "topics": ["Math", "Bit Manipulation"],
        "description": (
            "Given two integers `a` and `b`, return their sum.\n\n"
            "**Example**\n\n```\nInput: a = 1, b = 2\nOutput: 3\n```"
        ),
        "signature": {"function": "getSum",
                       "params": [{"name": "a", "type": "int"}, {"name": "b", "type": "int"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def getSum(self, a, b):
        return a + b
''',
        "tests": [
            {"input": [1, 2], "output": 3, "sample": True},
            {"input": [2, 3], "output": 5, "sample": True},
            {"input": [-2, 3], "output": 1, "sample": False},
        ],
    },
    {
        "slug": "number-of-1-bits", "title": "Number of 1 Bits", "difficulty": "E",
        "topics": ["Bit Manipulation"],
        "description": (
            "Given a non-negative integer `n`, return the number of `1` bits in its "
            "binary representation (its Hamming weight).\n\n"
            "**Example**\n\n```\nInput: n = 11\nOutput: 3\n```"
        ),
        "signature": {"function": "hammingWeight",
                       "params": [{"name": "n", "type": "int"}], "returns": "int"},
        "reference": '''\
class Solution:
    def hammingWeight(self, n):
        return bin(n).count('1')
''',
        "tests": [
            {"input": [11], "output": 3, "sample": True},
            {"input": [128], "output": 1, "sample": True},
            {"input": [255], "output": 8, "sample": False},
        ],
    },
    {
        "slug": "counting-bits", "title": "Counting Bits", "difficulty": "E",
        "topics": ["Dynamic Programming", "Bit Manipulation"],
        "description": (
            "Given an integer `n`, return an array `ans` of length `n + 1` where "
            "`ans[i]` is the number of `1` bits in `i`.\n\n"
            "**Example**\n\n```\nInput: n = 2\nOutput: [0,1,1]\n```"
        ),
        "signature": {"function": "countBits",
                       "params": [{"name": "n", "type": "int"}], "returns": "int[]"},
        "reference": '''\
class Solution:
    def countBits(self, n):
        dp = [0] * (n + 1)
        for i in range(1, n + 1):
            dp[i] = dp[i >> 1] + (i & 1)
        return dp
''',
        "tests": [
            {"input": [2], "output": [0, 1, 1], "sample": True},
            {"input": [5], "output": [0, 1, 1, 2, 1, 2], "sample": True},
            {"input": [0], "output": [0], "sample": False},
        ],
    },
    {
        "slug": "missing-number", "title": "Missing Number", "difficulty": "E",
        "topics": ["Array", "Math", "Bit Manipulation"],
        "description": (
            "Given an array `nums` containing `n` distinct numbers in the range "
            "`[0, n]`, return the only number in the range that is missing.\n\n"
            "**Example**\n\n```\nInput: nums = [3,0,1]\nOutput: 2\n```"
        ),
        "signature": {"function": "missingNumber",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def missingNumber(self, nums):
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)
''',
        "tests": [
            {"input": [[3, 0, 1]], "output": 2, "sample": True},
            {"input": [[0, 1]], "output": 2, "sample": True},
            {"input": [[9, 6, 4, 2, 3, 5, 7, 0, 1]], "output": 8, "sample": False},
        ],
    },

    # ── Dynamic Programming ────────────────────────────────────────────────────
    {
        "slug": "climbing-stairs", "title": "Climbing Stairs", "difficulty": "E",
        "topics": ["Math", "Dynamic Programming"],
        "description": (
            "You climb a staircase of `n` steps, taking `1` or `2` steps at a time. "
            "Return the number of distinct ways to reach the top.\n\n"
            "**Example**\n\n```\nInput: n = 3\nOutput: 3\n```"
        ),
        "signature": {"function": "climbStairs",
                       "params": [{"name": "n", "type": "int"}], "returns": "int"},
        "reference": '''\
class Solution:
    def climbStairs(self, n):
        a, b = 1, 1
        for _ in range(n):
            a, b = b, a + b
        return a
''',
        "tests": [
            {"input": [2], "output": 2, "sample": True},
            {"input": [3], "output": 3, "sample": True},
            {"input": [5], "output": 8, "sample": False},
        ],
    },
    {
        "slug": "coin-change", "title": "Coin Change", "difficulty": "M",
        "topics": ["Array", "Dynamic Programming", "BFS"],
        "description": (
            "Given coin denominations `coins` and a total `amount`, return the fewest "
            "coins needed to make up `amount`, or `-1` if it cannot be made.\n\n"
            "**Example**\n\n```\nInput: coins = [1,2,5], amount = 11\nOutput: 3\n```"
        ),
        "signature": {"function": "coinChange",
                       "params": [{"name": "coins", "type": "int[]"}, {"name": "amount", "type": "int"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def coinChange(self, coins, amount):
        INF = float('inf')
        dp = [0] + [INF] * amount
        for c in coins:
            for x in range(c, amount + 1):
                dp[x] = min(dp[x], dp[x - c] + 1)
        return dp[amount] if dp[amount] != INF else -1
''',
        "tests": [
            {"input": [[1, 2, 5], 11], "output": 3, "sample": True},
            {"input": [[2], 3], "output": -1, "sample": True},
            {"input": [[1], 0], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "longest-increasing-subsequence", "title": "Longest Increasing Subsequence",
        "difficulty": "M", "topics": ["Array", "Binary Search", "Dynamic Programming"],
        "description": (
            "Given an integer array `nums`, return the length of the longest strictly "
            "increasing subsequence.\n\n"
            "**Example**\n\n```\nInput: nums = [10,9,2,5,3,7,101,18]\nOutput: 4\n```"
        ),
        "signature": {"function": "lengthOfLIS",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def lengthOfLIS(self, nums):
        import bisect
        sub = []
        for x in nums:
            i = bisect.bisect_left(sub, x)
            if i == len(sub):
                sub.append(x)
            else:
                sub[i] = x
        return len(sub)
''',
        "tests": [
            {"input": [[10, 9, 2, 5, 3, 7, 101, 18]], "output": 4, "sample": True},
            {"input": [[0, 1, 0, 3, 2, 3]], "output": 4, "sample": True},
            {"input": [[7, 7, 7, 7]], "output": 1, "sample": False},
        ],
    },
    {
        "slug": "longest-common-subsequence", "title": "Longest Common Subsequence",
        "difficulty": "M", "topics": ["String", "Dynamic Programming"],
        "description": (
            "Given two strings `text1` and `text2`, return the length of their longest "
            "common subsequence, or `0` if there is none.\n\n"
            "**Example**\n\n```\nInput: text1 = \"abcde\", text2 = \"ace\"\nOutput: 3\n```"
        ),
        "signature": {"function": "longestCommonSubsequence",
                       "params": [{"name": "text1", "type": "string"}, {"name": "text2", "type": "string"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def longestCommonSubsequence(self, text1, text2):
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m):
            for j in range(n):
                if text1[i] == text2[j]:
                    dp[i + 1][j + 1] = dp[i][j] + 1
                else:
                    dp[i + 1][j + 1] = max(dp[i][j + 1], dp[i + 1][j])
        return dp[m][n]
''',
        "tests": [
            {"input": ["abcde", "ace"], "output": 3, "sample": True},
            {"input": ["abc", "abc"], "output": 3, "sample": True},
            {"input": ["abc", "def"], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "word-break", "title": "Word Break", "difficulty": "M",
        "topics": ["Hash Table", "String", "Dynamic Programming"],
        "description": (
            "Given a string `s` and a dictionary `wordDict`, return `true` if `s` can be "
            "segmented into a space-separated sequence of one or more dictionary words.\n\n"
            "**Example**\n\n```\nInput: s = \"leetcode\", wordDict = [\"leet\",\"code\"]\nOutput: true\n```"
        ),
        "signature": {"function": "wordBreak",
                       "params": [{"name": "s", "type": "string"}, {"name": "wordDict", "type": "string[]"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def wordBreak(self, s, wordDict):
        words = set(wordDict)
        n = len(s)
        dp = [True] + [False] * n
        for i in range(1, n + 1):
            for j in range(i):
                if dp[j] and s[j:i] in words:
                    dp[i] = True
                    break
        return dp[n]
''',
        "tests": [
            {"input": ["leetcode", ["leet", "code"]], "output": True, "sample": True},
            {"input": ["applepenapple", ["apple", "pen"]], "output": True, "sample": True},
            {"input": ["catsandog", ["cats", "dog", "sand", "and", "cat"]], "output": False, "sample": False},
        ],
    },
    {
        "slug": "combination-sum", "title": "Combination Sum", "difficulty": "M",
        "topics": ["Array", "Backtracking"],
        "description": (
            "Given distinct integers `candidates` and a `target`, return all unique "
            "combinations that sum to `target`. Each number may be used unlimited times. "
            "Each combination is sorted ascending and the list of combinations is sorted.\n\n"
            "**Example**\n\n```\nInput: candidates = [2,3,6,7], target = 7\nOutput: [[2,2,3],[7]]\n```"
        ),
        "signature": {"function": "combinationSum",
                       "params": [{"name": "candidates", "type": "int[]"}, {"name": "target", "type": "int"}],
                       "returns": "int[][]"},
        "reference": '''\
class Solution:
    def combinationSum(self, candidates, target):
        candidates.sort()
        res = []
        def dfs(start, remain, path):
            if remain == 0:
                res.append(path[:])
                return
            for i in range(start, len(candidates)):
                if candidates[i] > remain:
                    break
                path.append(candidates[i])
                dfs(i, remain - candidates[i], path)
                path.pop()
        dfs(0, target, [])
        return res
''',
        "tests": [
            {"input": [[2, 3, 6, 7], 7], "output": [[2, 2, 3], [7]], "sample": True},
            {"input": [[2, 3, 5], 8], "output": [[2, 2, 2, 2], [2, 3, 3], [3, 5]], "sample": True},
            {"input": [[2], 1], "output": [], "sample": False},
        ],
    },
    {
        "slug": "house-robber", "title": "House Robber", "difficulty": "M",
        "topics": ["Array", "Dynamic Programming"],
        "description": (
            "Given `nums` of house values along a street, return the maximum you can rob "
            "without robbing two adjacent houses.\n\n"
            "**Example**\n\n```\nInput: nums = [2,7,9,3,1]\nOutput: 12\n```"
        ),
        "signature": {"function": "rob",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def rob(self, nums):
        prev = cur = 0
        for x in nums:
            prev, cur = cur, max(cur, prev + x)
        return cur
''',
        "tests": [
            {"input": [[1, 2, 3, 1]], "output": 4, "sample": True},
            {"input": [[2, 7, 9, 3, 1]], "output": 12, "sample": True},
            {"input": [[2, 1, 1, 2]], "output": 4, "sample": False},
        ],
    },
    {
        "slug": "house-robber-ii", "title": "House Robber II", "difficulty": "M",
        "topics": ["Array", "Dynamic Programming"],
        "description": (
            "Houses are arranged in a circle, so the first and last are adjacent. Given "
            "`nums`, return the maximum you can rob without robbing two adjacent houses.\n\n"
            "**Example**\n\n```\nInput: nums = [2,3,2]\nOutput: 3\n```"
        ),
        "signature": {"function": "rob",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def rob(self, nums):
        if len(nums) == 1:
            return nums[0]
        def line(arr):
            prev = cur = 0
            for x in arr:
                prev, cur = cur, max(cur, prev + x)
            return cur
        return max(line(nums[1:]), line(nums[:-1]))
''',
        "tests": [
            {"input": [[2, 3, 2]], "output": 3, "sample": True},
            {"input": [[1, 2, 3, 1]], "output": 4, "sample": True},
            {"input": [[1, 2, 3]], "output": 3, "sample": False},
        ],
    },
    {
        "slug": "decode-ways", "title": "Decode Ways", "difficulty": "M",
        "topics": ["String", "Dynamic Programming"],
        "description": (
            "A message of digits is encoded with `'A'->1 ... 'Z'->26`. Given a digit "
            "string `s`, return the number of ways to decode it.\n\n"
            "**Example**\n\n```\nInput: s = \"226\"\nOutput: 3\n```"
        ),
        "signature": {"function": "numDecodings",
                       "params": [{"name": "s", "type": "string"}], "returns": "int"},
        "reference": '''\
class Solution:
    def numDecodings(self, s):
        if not s or s[0] == '0':
            return 0
        n = len(s)
        dp = [0] * (n + 1)
        dp[0] = dp[1] = 1
        for i in range(2, n + 1):
            if s[i - 1] != '0':
                dp[i] += dp[i - 1]
            if 10 <= int(s[i - 2:i]) <= 26:
                dp[i] += dp[i - 2]
        return dp[n]
''',
        "tests": [
            {"input": ["12"], "output": 2, "sample": True},
            {"input": ["226"], "output": 3, "sample": True},
            {"input": ["06"], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "unique-paths", "title": "Unique Paths", "difficulty": "M",
        "topics": ["Math", "Dynamic Programming", "Combinatorics"],
        "description": (
            "A robot on an `m x n` grid starts at the top-left and moves only right or "
            "down. Return the number of unique paths to the bottom-right corner.\n\n"
            "**Example**\n\n```\nInput: m = 3, n = 7\nOutput: 28\n```"
        ),
        "signature": {"function": "uniquePaths",
                       "params": [{"name": "m", "type": "int"}, {"name": "n", "type": "int"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def uniquePaths(self, m, n):
        from math import comb
        return comb(m + n - 2, m - 1)
''',
        "tests": [
            {"input": [3, 7], "output": 28, "sample": True},
            {"input": [3, 2], "output": 3, "sample": True},
            {"input": [1, 1], "output": 1, "sample": False},
        ],
    },
    {
        "slug": "jump-game", "title": "Jump Game", "difficulty": "M",
        "topics": ["Array", "Dynamic Programming", "Greedy"],
        "description": (
            "Given `nums` where `nums[i]` is the maximum jump length from index `i`, "
            "starting at index `0`, return `true` if you can reach the last index.\n\n"
            "**Example**\n\n```\nInput: nums = [2,3,1,1,4]\nOutput: true\n```"
        ),
        "signature": {"function": "canJump",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "bool"},
        "reference": '''\
class Solution:
    def canJump(self, nums):
        reach = 0
        for i, x in enumerate(nums):
            if i > reach:
                return False
            reach = max(reach, i + x)
        return True
''',
        "tests": [
            {"input": [[2, 3, 1, 1, 4]], "output": True, "sample": True},
            {"input": [[3, 2, 1, 0, 4]], "output": False, "sample": True},
            {"input": [[0]], "output": True, "sample": False},
        ],
    },

    # ── Graph ────────────────────────────────────────────────────────────────
    {
        "slug": "course-schedule", "title": "Course Schedule", "difficulty": "M",
        "topics": ["Graph", "Topological Sort", "DFS", "BFS"],
        "description": (
            "There are `numCourses` courses labeled `0..numCourses-1`. `prerequisites[i] "
            "= [a, b]` means you must take `b` before `a`. Return `true` if you can "
            "finish all courses.\n\n"
            "**Example**\n\n```\nInput: numCourses = 2, prerequisites = [[1,0]]\nOutput: true\n```"
        ),
        "signature": {"function": "canFinish",
                       "params": [{"name": "numCourses", "type": "int"},
                                  {"name": "prerequisites", "type": "int[][]"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def canFinish(self, numCourses, prerequisites):
        from collections import deque
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)
            indeg[a] += 1
        q = deque(i for i in range(numCourses) if indeg[i] == 0)
        seen = 0
        while q:
            n = q.popleft()
            seen += 1
            for m in graph[n]:
                indeg[m] -= 1
                if indeg[m] == 0:
                    q.append(m)
        return seen == numCourses
''',
        "tests": [
            {"input": [2, [[1, 0]]], "output": True, "sample": True},
            {"input": [2, [[1, 0], [0, 1]]], "output": False, "sample": True},
            {"input": [1, []], "output": True, "sample": False},
        ],
    },
    {
        "slug": "pacific-atlantic-water-flow", "title": "Pacific Atlantic Water Flow",
        "difficulty": "M", "topics": ["Array", "DFS", "BFS", "Matrix"],
        "description": (
            "Given an `m x n` grid `heights`, water flows to neighbors of equal or lower "
            "height. The Pacific touches the top and left edges, the Atlantic the bottom "
            "and right. Return all cells `[r, c]` from which water can reach both oceans, "
            "sorted ascending.\n\n"
            "**Example**\n\n```\nInput: heights = [[1,1],[1,1]]\nOutput: [[0,0],[0,1],[1,0],[1,1]]\n```"
        ),
        "signature": {"function": "pacificAtlantic",
                       "params": [{"name": "heights", "type": "int[][]"}], "returns": "int[][]"},
        "reference": '''\
class Solution:
    def pacificAtlantic(self, heights):
        if not heights or not heights[0]:
            return []
        rows, cols = len(heights), len(heights[0])
        pac, atl = set(), set()
        def dfs(r, c, visited, prev):
            if (r, c) in visited or r < 0 or c < 0 or r >= rows or c >= cols or heights[r][c] < prev:
                return
            visited.add((r, c))
            h = heights[r][c]
            dfs(r + 1, c, visited, h); dfs(r - 1, c, visited, h)
            dfs(r, c + 1, visited, h); dfs(r, c - 1, visited, h)
        for c in range(cols):
            dfs(0, c, pac, heights[0][c])
            dfs(rows - 1, c, atl, heights[rows - 1][c])
        for r in range(rows):
            dfs(r, 0, pac, heights[r][0])
            dfs(r, cols - 1, atl, heights[r][cols - 1])
        return sorted([r, c] for r, c in (pac & atl))
''',
        "tests": [
            {"input": [[[1, 1], [1, 1]]],
             "output": [[0, 0], [0, 1], [1, 0], [1, 1]], "sample": True},
            {"input": [[[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]],
             "output": [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]], "sample": True},
            {"input": [[[1]]], "output": [[0, 0]], "sample": False},
        ],
    },
    {
        "slug": "longest-consecutive-sequence", "title": "Longest Consecutive Sequence",
        "difficulty": "M", "topics": ["Array", "Hash Table", "Union Find"],
        "description": (
            "Given an unsorted array `nums`, return the length of the longest run of "
            "consecutive integers. Run in O(n) time.\n\n"
            "**Example**\n\n```\nInput: nums = [100,4,200,1,3,2]\nOutput: 4\n```"
        ),
        "signature": {"function": "longestConsecutive",
                       "params": [{"name": "nums", "type": "int[]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def longestConsecutive(self, nums):
        s = set(nums)
        best = 0
        for x in s:
            if x - 1 not in s:
                y = x
                while y + 1 in s:
                    y += 1
                best = max(best, y - x + 1)
        return best
''',
        "tests": [
            {"input": [[100, 4, 200, 1, 3, 2]], "output": 4, "sample": True},
            {"input": [[0, 3, 7, 2, 5, 8, 4, 6, 0, 1]], "output": 9, "sample": True},
            {"input": [[]], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "graph-valid-tree", "title": "Graph Valid Tree", "difficulty": "M",
        "topics": ["Graph", "Union Find", "DFS", "BFS"],
        "description": (
            "Given `n` nodes labeled `0..n-1` and an undirected edge list `edges`, return "
            "`true` if the graph is a valid tree (connected and acyclic).\n\n"
            "**Example**\n\n```\nInput: n = 5, edges = [[0,1],[0,2],[0,3],[1,4]]\nOutput: true\n```"
        ),
        "signature": {"function": "validTree",
                       "params": [{"name": "n", "type": "int"}, {"name": "edges", "type": "int[][]"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def validTree(self, n, edges):
        if len(edges) != n - 1:
            return False
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
        return True
''',
        "tests": [
            {"input": [5, [[0, 1], [0, 2], [0, 3], [1, 4]]], "output": True, "sample": True},
            {"input": [5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]], "output": False, "sample": True},
            {"input": [1, []], "output": True, "sample": False},
        ],
    },
    {
        "slug": "number-of-connected-components",
        "title": "Number of Connected Components in an Undirected Graph", "difficulty": "M",
        "topics": ["Graph", "Union Find", "DFS", "BFS"],
        "description": (
            "Given `n` nodes labeled `0..n-1` and an undirected edge list `edges`, return "
            "the number of connected components.\n\n"
            "**Example**\n\n```\nInput: n = 5, edges = [[0,1],[1,2],[3,4]]\nOutput: 2\n```"
        ),
        "signature": {"function": "countComponents",
                       "params": [{"name": "n", "type": "int"}, {"name": "edges", "type": "int[][]"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def countComponents(self, n, edges):
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        comp = n
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                comp -= 1
        return comp
''',
        "tests": [
            {"input": [5, [[0, 1], [1, 2], [3, 4]]], "output": 2, "sample": True},
            {"input": [5, [[0, 1], [1, 2], [2, 3], [3, 4]]], "output": 1, "sample": True},
            {"input": [4, []], "output": 4, "sample": False},
        ],
    },

    # ── Interval ─────────────────────────────────────────────────────────────
    {
        "slug": "insert-interval", "title": "Insert Interval", "difficulty": "M",
        "topics": ["Array", "Intervals"],
        "description": (
            "Given a sorted list of non-overlapping `intervals` and a `newInterval`, "
            "insert it and merge as needed, returning the resulting sorted list.\n\n"
            "**Example**\n\n```\nInput: intervals = [[1,3],[6,9]], newInterval = [2,5]\nOutput: [[1,5],[6,9]]\n```"
        ),
        "signature": {"function": "insert",
                       "params": [{"name": "intervals", "type": "int[][]"},
                                  {"name": "newInterval", "type": "int[]"}],
                       "returns": "int[][]"},
        "reference": '''\
class Solution:
    def insert(self, intervals, newInterval):
        res = []
        i, n = 0, len(intervals)
        while i < n and intervals[i][1] < newInterval[0]:
            res.append(intervals[i]); i += 1
        while i < n and intervals[i][0] <= newInterval[1]:
            newInterval = [min(newInterval[0], intervals[i][0]), max(newInterval[1], intervals[i][1])]
            i += 1
        res.append(newInterval)
        while i < n:
            res.append(intervals[i]); i += 1
        return res
''',
        "tests": [
            {"input": [[[1, 3], [6, 9]], [2, 5]], "output": [[1, 5], [6, 9]], "sample": True},
            {"input": [[[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]],
             "output": [[1, 2], [3, 10], [12, 16]], "sample": True},
            {"input": [[], [5, 7]], "output": [[5, 7]], "sample": False},
        ],
    },
    {
        "slug": "merge-intervals", "title": "Merge Intervals", "difficulty": "M",
        "topics": ["Array", "Sorting", "Intervals"],
        "description": (
            "Given an array of `intervals`, merge all overlapping intervals and return "
            "the non-overlapping intervals that cover all the input, sorted ascending.\n\n"
            "**Example**\n\n```\nInput: intervals = [[1,3],[2,6],[8,10],[15,18]]\nOutput: [[1,6],[8,10],[15,18]]\n```"
        ),
        "signature": {"function": "merge",
                       "params": [{"name": "intervals", "type": "int[][]"}], "returns": "int[][]"},
        "reference": '''\
class Solution:
    def merge(self, intervals):
        intervals.sort()
        res = []
        for iv in intervals:
            if res and iv[0] <= res[-1][1]:
                res[-1][1] = max(res[-1][1], iv[1])
            else:
                res.append(iv[:])
        return res
''',
        "tests": [
            {"input": [[[1, 3], [2, 6], [8, 10], [15, 18]]],
             "output": [[1, 6], [8, 10], [15, 18]], "sample": True},
            {"input": [[[1, 4], [4, 5]]], "output": [[1, 5]], "sample": True},
            {"input": [[[6, 8], [1, 5], [2, 3]]], "output": [[1, 5], [6, 8]], "sample": False},
        ],
    },
    {
        "slug": "non-overlapping-intervals", "title": "Non-overlapping Intervals",
        "difficulty": "M", "topics": ["Array", "Greedy", "Sorting", "Intervals"],
        "description": (
            "Given an array of `intervals`, return the minimum number to remove so the "
            "rest are non-overlapping.\n\n"
            "**Example**\n\n```\nInput: intervals = [[1,2],[2,3],[3,4],[1,3]]\nOutput: 1\n```"
        ),
        "signature": {"function": "eraseOverlapIntervals",
                       "params": [{"name": "intervals", "type": "int[][]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def eraseOverlapIntervals(self, intervals):
        intervals.sort(key=lambda x: x[1])
        count = 0
        end = float('-inf')
        for s, e in intervals:
            if s >= end:
                end = e
            else:
                count += 1
        return count
''',
        "tests": [
            {"input": [[[1, 2], [2, 3], [3, 4], [1, 3]]], "output": 1, "sample": True},
            {"input": [[[1, 2], [1, 2], [1, 2]]], "output": 2, "sample": True},
            {"input": [[[1, 2], [2, 3]]], "output": 0, "sample": False},
        ],
    },
    {
        "slug": "meeting-rooms", "title": "Meeting Rooms", "difficulty": "E",
        "topics": ["Array", "Sorting", "Intervals"],
        "description": (
            "Given meeting time `intervals`, return `true` if a person could attend all "
            "meetings (no two overlap).\n\n"
            "**Example**\n\n```\nInput: intervals = [[0,30],[5,10],[15,20]]\nOutput: false\n```"
        ),
        "signature": {"function": "canAttendMeetings",
                       "params": [{"name": "intervals", "type": "int[][]"}], "returns": "bool"},
        "reference": '''\
class Solution:
    def canAttendMeetings(self, intervals):
        intervals.sort()
        for i in range(1, len(intervals)):
            if intervals[i][0] < intervals[i - 1][1]:
                return False
        return True
''',
        "tests": [
            {"input": [[[0, 30], [5, 10], [15, 20]]], "output": False, "sample": True},
            {"input": [[[7, 10], [2, 4]]], "output": True, "sample": True},
            {"input": [[]], "output": True, "sample": False},
        ],
    },
    {
        "slug": "meeting-rooms-ii", "title": "Meeting Rooms II", "difficulty": "M",
        "topics": ["Array", "Two Pointers", "Greedy", "Sorting", "Heap", "Intervals"],
        "description": (
            "Given meeting time `intervals`, return the minimum number of conference "
            "rooms required.\n\n"
            "**Example**\n\n```\nInput: intervals = [[0,30],[5,10],[15,20]]\nOutput: 2\n```"
        ),
        "signature": {"function": "minMeetingRooms",
                       "params": [{"name": "intervals", "type": "int[][]"}], "returns": "int"},
        "reference": '''\
class Solution:
    def minMeetingRooms(self, intervals):
        if not intervals:
            return 0
        starts = sorted(i[0] for i in intervals)
        ends = sorted(i[1] for i in intervals)
        rooms = maxr = 0
        s = e = 0
        while s < len(starts):
            if starts[s] < ends[e]:
                rooms += 1; s += 1
                maxr = max(maxr, rooms)
            else:
                rooms -= 1; e += 1
        return maxr
''',
        "tests": [
            {"input": [[[0, 30], [5, 10], [15, 20]]], "output": 2, "sample": True},
            {"input": [[[7, 10], [2, 4]]], "output": 1, "sample": True},
            {"input": [[]], "output": 0, "sample": False},
        ],
    },

    # ── Linked List ────────────────────────────────────────────────────────────
    {
        "slug": "reverse-linked-list", "title": "Reverse Linked List", "difficulty": "E",
        "topics": ["Linked List", "Recursion"],
        "description": (
            "Given the `head` of a singly linked list (level-order array of values), "
            "reverse the list and return the new head.\n\n"
            "**Example**\n\n```\nInput: head = [1,2,3,4,5]\nOutput: [5,4,3,2,1]\n```"
        ),
        "signature": {"function": "reverseList",
                       "params": [{"name": "head", "type": "ListNode"}], "returns": "ListNode"},
        "reference": '''\
class Solution:
    def reverseList(self, head):
        prev = None
        while head:
            nxt = head.next
            head.next = prev
            prev = head
            head = nxt
        return prev
''',
        "tests": [
            {"input": [[1, 2, 3, 4, 5]], "output": [5, 4, 3, 2, 1], "sample": True},
            {"input": [[]], "output": [], "sample": True},
            {"input": [[1, 2]], "output": [2, 1], "sample": False},
        ],
    },
    {
        "slug": "remove-nth-node-from-end-of-list",
        "title": "Remove Nth Node From End of List", "difficulty": "M",
        "topics": ["Linked List", "Two Pointers"],
        "description": (
            "Given the `head` of a linked list, remove the `n`-th node from the end and "
            "return the head.\n\n"
            "**Example**\n\n```\nInput: head = [1,2,3,4,5], n = 2\nOutput: [1,2,3,5]\n```"
        ),
        "signature": {"function": "removeNthFromEnd",
                       "params": [{"name": "head", "type": "ListNode"}, {"name": "n", "type": "int"}],
                       "returns": "ListNode"},
        "reference": '''\
class Solution:
    def removeNthFromEnd(self, head, n):
        dummy = ListNode(0)
        dummy.next = head
        fast = slow = dummy
        for _ in range(n):
            fast = fast.next
        while fast.next:
            fast = fast.next
            slow = slow.next
        slow.next = slow.next.next
        return dummy.next
''',
        "tests": [
            {"input": [[1, 2, 3, 4, 5], 2], "output": [1, 2, 3, 5], "sample": True},
            {"input": [[1], 1], "output": [], "sample": True},
            {"input": [[1, 2], 1], "output": [1], "sample": False},
        ],
    },
    {
        "slug": "reorder-list", "title": "Reorder List", "difficulty": "M",
        "topics": ["Linked List", "Two Pointers", "Stack", "Recursion"],
        "description": (
            "Given the `head` of a list `L0 -> L1 -> ... -> Ln-1 -> Ln`, reorder it to "
            "`L0 -> Ln -> L1 -> Ln-1 -> ...` in place and return the head.\n\n"
            "**Example**\n\n```\nInput: head = [1,2,3,4]\nOutput: [1,4,2,3]\n```"
        ),
        "signature": {"function": "reorderList",
                       "params": [{"name": "head", "type": "ListNode"}], "returns": "ListNode"},
        "reference": '''\
class Solution:
    def reorderList(self, head):
        if not head:
            return head
        slow = fast = head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next
        second = slow.next
        slow.next = None
        prev = None
        while second:
            nxt = second.next
            second.next = prev
            prev = second
            second = nxt
        first, second = head, prev
        while second:
            t1, t2 = first.next, second.next
            first.next = second
            second.next = t1
            first, second = t1, t2
        return head
''',
        "tests": [
            {"input": [[1, 2, 3, 4]], "output": [1, 4, 2, 3], "sample": True},
            {"input": [[1, 2, 3, 4, 5]], "output": [1, 5, 2, 4, 3], "sample": True},
            {"input": [[1]], "output": [1], "sample": False},
        ],
    },

    # ── Matrix ───────────────────────────────────────────────────────────────
    {
        "slug": "set-matrix-zeroes", "title": "Set Matrix Zeroes", "difficulty": "M",
        "topics": ["Array", "Hash Table", "Matrix"],
        "description": (
            "Given an `m x n` integer matrix, if an element is `0`, set its entire row "
            "and column to `0`, in place. Return the modified matrix.\n\n"
            "**Example**\n\n```\nInput: matrix = [[1,1,1],[1,0,1],[1,1,1]]\nOutput: [[1,0,1],[0,0,0],[1,0,1]]\n```"
        ),
        "signature": {"function": "setZeroes",
                       "params": [{"name": "matrix", "type": "int[][]"}], "returns": "int[][]"},
        "reference": '''\
class Solution:
    def setZeroes(self, matrix):
        rows, cols = set(), set()
        for i, row in enumerate(matrix):
            for j, v in enumerate(row):
                if v == 0:
                    rows.add(i); cols.add(j)
        for i in range(len(matrix)):
            for j in range(len(matrix[0])):
                if i in rows or j in cols:
                    matrix[i][j] = 0
        return matrix
''',
        "tests": [
            {"input": [[[1, 1, 1], [1, 0, 1], [1, 1, 1]]],
             "output": [[1, 0, 1], [0, 0, 0], [1, 0, 1]], "sample": True},
            {"input": [[[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]]],
             "output": [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]], "sample": True},
            {"input": [[[1], [0], [3]]], "output": [[0], [0], [0]], "sample": False},
        ],
    },
    {
        "slug": "spiral-matrix", "title": "Spiral Matrix", "difficulty": "M",
        "topics": ["Array", "Matrix", "Simulation"],
        "description": (
            "Given an `m x n` matrix, return all its elements in spiral order.\n\n"
            "**Example**\n\n```\nInput: matrix = [[1,2,3],[4,5,6],[7,8,9]]\nOutput: [1,2,3,6,9,8,7,4,5]\n```"
        ),
        "signature": {"function": "spiralOrder",
                       "params": [{"name": "matrix", "type": "int[][]"}], "returns": "int[]"},
        "reference": '''\
class Solution:
    def spiralOrder(self, matrix):
        res = []
        while matrix:
            res += matrix.pop(0)
            matrix = [list(r) for r in zip(*matrix)][::-1]
        return res
''',
        "tests": [
            {"input": [[[1, 2, 3], [4, 5, 6], [7, 8, 9]]],
             "output": [1, 2, 3, 6, 9, 8, 7, 4, 5], "sample": True},
            {"input": [[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]],
             "output": [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7], "sample": True},
            {"input": [[[1], [2], [3]]], "output": [1, 2, 3], "sample": False},
        ],
    },
    {
        "slug": "rotate-image", "title": "Rotate Image", "difficulty": "M",
        "topics": ["Array", "Math", "Matrix"],
        "description": (
            "Given an `n x n` matrix representing an image, rotate it 90 degrees "
            "clockwise in place. Return the rotated matrix.\n\n"
            "**Example**\n\n```\nInput: matrix = [[1,2,3],[4,5,6],[7,8,9]]\nOutput: [[7,4,1],[8,5,2],[9,6,3]]\n```"
        ),
        "signature": {"function": "rotate",
                       "params": [{"name": "matrix", "type": "int[][]"}], "returns": "int[][]"},
        "reference": '''\
class Solution:
    def rotate(self, matrix):
        matrix.reverse()
        n = len(matrix)
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        return matrix
''',
        "tests": [
            {"input": [[[1, 2, 3], [4, 5, 6], [7, 8, 9]]],
             "output": [[7, 4, 1], [8, 5, 2], [9, 6, 3]], "sample": True},
            {"input": [[[1, 2], [3, 4]]], "output": [[3, 1], [4, 2]], "sample": True},
            {"input": [[[9]]], "output": [[9]], "sample": False},
        ],
    },
    {
        "slug": "word-search", "title": "Word Search", "difficulty": "M",
        "topics": ["Array", "String", "Backtracking", "Matrix"],
        "description": (
            "Given a `board` (each row a string of letters) and a `word`, return `true` "
            "if `word` can be formed from letters of adjacent (horizontal/vertical) "
            "cells, where each cell is used at most once.\n\n"
            "**Example**\n\n```\nInput: board = [\"ABCE\",\"SFCS\",\"ADEE\"], word = \"ABCCED\"\nOutput: true\n```"
        ),
        "signature": {"function": "exist",
                       "params": [{"name": "board", "type": "string[]"}, {"name": "word", "type": "string"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def exist(self, board, word):
        grid = [list(r) for r in board]
        rows, cols = len(grid), len(grid[0])
        def dfs(r, c, i):
            if i == len(word):
                return True
            if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] != word[i]:
                return False
            tmp = grid[r][c]
            grid[r][c] = '#'
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                     dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
            grid[r][c] = tmp
            return found
        for r in range(rows):
            for c in range(cols):
                if dfs(r, c, 0):
                    return True
        return False
''',
        "tests": [
            {"input": [["ABCE", "SFCS", "ADEE"], "ABCCED"], "output": True, "sample": True},
            {"input": [["ABCE", "SFCS", "ADEE"], "SEE"], "output": True, "sample": True},
            {"input": [["ABCE", "SFCS", "ADEE"], "ABCB"], "output": False, "sample": False},
        ],
    },

    # ── String ───────────────────────────────────────────────────────────────
    {
        "slug": "longest-substring-without-repeating-characters",
        "title": "Longest Substring Without Repeating Characters", "difficulty": "M",
        "topics": ["Hash Table", "String", "Sliding Window"],
        "description": (
            "Given a string `s`, return the length of the longest substring without "
            "repeating characters.\n\n"
            "**Example**\n\n```\nInput: s = \"abcabcbb\"\nOutput: 3\n```"
        ),
        "signature": {"function": "lengthOfLongestSubstring",
                       "params": [{"name": "s", "type": "string"}], "returns": "int"},
        "reference": '''\
class Solution:
    def lengthOfLongestSubstring(self, s):
        seen = {}
        l = 0
        res = 0
        for r, ch in enumerate(s):
            if ch in seen and seen[ch] >= l:
                l = seen[ch] + 1
            seen[ch] = r
            res = max(res, r - l + 1)
        return res
''',
        "tests": [
            {"input": ["abcabcbb"], "output": 3, "sample": True},
            {"input": ["bbbbb"], "output": 1, "sample": True},
            {"input": ["pwwkew"], "output": 3, "sample": False},
        ],
    },
    {
        "slug": "longest-repeating-character-replacement",
        "title": "Longest Repeating Character Replacement", "difficulty": "M",
        "topics": ["Hash Table", "String", "Sliding Window"],
        "description": (
            "Given a string `s` of uppercase letters and an integer `k`, you may change "
            "up to `k` characters. Return the length of the longest substring of a "
            "single repeated letter achievable.\n\n"
            "**Example**\n\n```\nInput: s = \"AABABBA\", k = 1\nOutput: 4\n```"
        ),
        "signature": {"function": "characterReplacement",
                       "params": [{"name": "s", "type": "string"}, {"name": "k", "type": "int"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def characterReplacement(self, s, k):
        from collections import Counter
        count = Counter()
        res = l = maxf = 0
        for r in range(len(s)):
            count[s[r]] += 1
            maxf = max(maxf, count[s[r]])
            while (r - l + 1) - maxf > k:
                count[s[l]] -= 1
                l += 1
            res = max(res, r - l + 1)
        return res
''',
        "tests": [
            {"input": ["ABAB", 2], "output": 4, "sample": True},
            {"input": ["AABABBA", 1], "output": 4, "sample": True},
            {"input": ["ABBBCC", 0], "output": 3, "sample": False},
        ],
    },
    {
        "slug": "minimum-window-substring", "title": "Minimum Window Substring",
        "difficulty": "H", "topics": ["Hash Table", "String", "Sliding Window"],
        "description": (
            "Given strings `s` and `t`, return the minimum window substring of `s` that "
            "contains every character of `t` (including multiplicities), or `\"\"` if "
            "none exists.\n\n"
            "**Example**\n\n```\nInput: s = \"ADOBECODEBANC\", t = \"ABC\"\nOutput: \"BANC\"\n```"
        ),
        "signature": {"function": "minWindow",
                       "params": [{"name": "s", "type": "string"}, {"name": "t", "type": "string"}],
                       "returns": "string"},
        "reference": '''\
class Solution:
    def minWindow(self, s, t):
        from collections import Counter
        if not s or not t:
            return ""
        need = Counter(t)
        missing = len(t)
        i = start = end = 0
        for j, ch in enumerate(s, 1):
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1
            if missing == 0:
                while i < j and need[s[i]] < 0:
                    need[s[i]] += 1
                    i += 1
                if end == 0 or j - i < end - start:
                    start, end = i, j
        return s[start:end]
''',
        "tests": [
            {"input": ["ADOBECODEBANC", "ABC"], "output": "BANC", "sample": True},
            {"input": ["a", "a"], "output": "a", "sample": True},
            {"input": ["a", "aa"], "output": "", "sample": False},
        ],
    },
    {
        "slug": "longest-palindromic-substring", "title": "Longest Palindromic Substring",
        "difficulty": "M", "topics": ["String", "Dynamic Programming"],
        "description": (
            "Given a string `s`, return the longest palindromic substring. When several "
            "share the maximum length, the earliest by center is returned.\n\n"
            "**Example**\n\n```\nInput: s = \"babad\"\nOutput: \"bab\"\n```"
        ),
        "signature": {"function": "longestPalindrome",
                       "params": [{"name": "s", "type": "string"}], "returns": "string"},
        "reference": '''\
class Solution:
    def longestPalindrome(self, s):
        if not s:
            return ""
        start = end = 0
        def expand(l, r):
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1
                r += 1
            return l + 1, r - 1
        for i in range(len(s)):
            l1, r1 = expand(i, i)
            if r1 - l1 > end - start:
                start, end = l1, r1
            l2, r2 = expand(i, i + 1)
            if r2 - l2 > end - start:
                start, end = l2, r2
        return s[start:end + 1]
''',
        "tests": [
            {"input": ["babad"], "output": "bab", "sample": True},
            {"input": ["cbbd"], "output": "bb", "sample": True},
            {"input": ["a"], "output": "a", "sample": False},
        ],
    },
    {
        "slug": "palindromic-substrings", "title": "Palindromic Substrings",
        "difficulty": "M", "topics": ["String", "Dynamic Programming"],
        "description": (
            "Given a string `s`, return the number of palindromic substrings "
            "(substrings at different positions count separately).\n\n"
            "**Example**\n\n```\nInput: s = \"aaa\"\nOutput: 6\n```"
        ),
        "signature": {"function": "countSubstrings",
                       "params": [{"name": "s", "type": "string"}], "returns": "int"},
        "reference": '''\
class Solution:
    def countSubstrings(self, s):
        n = len(s)
        count = 0
        for center in range(2 * n - 1):
            l = center // 2
            r = l + center % 2
            while l >= 0 and r < n and s[l] == s[r]:
                count += 1
                l -= 1
                r += 1
        return count
''',
        "tests": [
            {"input": ["abc"], "output": 3, "sample": True},
            {"input": ["aaa"], "output": 6, "sample": True},
            {"input": ["abba"], "output": 6, "sample": False},
        ],
    },

    # ── Tree ─────────────────────────────────────────────────────────────────
    {
        "slug": "same-tree", "title": "Same Tree", "difficulty": "E",
        "topics": ["Tree", "DFS", "BFS", "Binary Tree"],
        "description": (
            "Given the roots `p` and `q` of two binary trees, return `true` if they are "
            "structurally identical with equal node values.\n\n"
            "**Example**\n\n```\nInput: p = [1,2,3], q = [1,2,3]\nOutput: true\n```"
        ),
        "signature": {"function": "isSameTree",
                       "params": [{"name": "p", "type": "TreeNode"}, {"name": "q", "type": "TreeNode"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def isSameTree(self, p, q):
        if not p and not q:
            return True
        if not p or not q or p.val != q.val:
            return False
        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)
''',
        "tests": [
            {"input": [[1, 2, 3], [1, 2, 3]], "output": True, "sample": True},
            {"input": [[1, 2], [1, None, 2]], "output": False, "sample": True},
            {"input": [[1, 2, 1], [1, 1, 2]], "output": False, "sample": False},
        ],
    },
    {
        "slug": "binary-tree-maximum-path-sum", "title": "Binary Tree Maximum Path Sum",
        "difficulty": "H", "topics": ["Tree", "DFS", "Dynamic Programming", "Binary Tree"],
        "description": (
            "A path is any sequence of connected nodes; each node appears at most once "
            "and the path need not pass through the root. Given `root`, return the "
            "maximum path sum of any non-empty path.\n\n"
            "**Example**\n\n```\nInput: root = [-10,9,20,null,null,15,7]\nOutput: 42\n```"
        ),
        "signature": {"function": "maxPathSum",
                       "params": [{"name": "root", "type": "TreeNode"}], "returns": "int"},
        "reference": '''\
class Solution:
    def maxPathSum(self, root):
        self.best = float('-inf')
        def dfs(node):
            if not node:
                return 0
            l = max(dfs(node.left), 0)
            r = max(dfs(node.right), 0)
            self.best = max(self.best, node.val + l + r)
            return node.val + max(l, r)
        dfs(root)
        return self.best
''',
        "tests": [
            {"input": [[1, 2, 3]], "output": 6, "sample": True},
            {"input": [[-10, 9, 20, None, None, 15, 7]], "output": 42, "sample": True},
            {"input": [[-3]], "output": -3, "sample": False},
        ],
    },
    {
        "slug": "binary-tree-level-order-traversal",
        "title": "Binary Tree Level Order Traversal", "difficulty": "M",
        "topics": ["Tree", "BFS", "Binary Tree"],
        "description": (
            "Given the `root` of a binary tree, return its level-order traversal: a list "
            "of levels, each a list of node values from left to right.\n\n"
            "**Example**\n\n```\nInput: root = [3,9,20,null,null,15,7]\nOutput: [[3],[9,20],[15,7]]\n```"
        ),
        "signature": {"function": "levelOrder",
                       "params": [{"name": "root", "type": "TreeNode"}], "returns": "int[][]"},
        "reference": '''\
class Solution:
    def levelOrder(self, root):
        if not root:
            return []
        res = []
        q = [root]
        while q:
            res.append([n.val for n in q])
            q = [c for n in q for c in (n.left, n.right) if c]
        return res
''',
        "tests": [
            {"input": [[3, 9, 20, None, None, 15, 7]], "output": [[3], [9, 20], [15, 7]], "sample": True},
            {"input": [[1]], "output": [[1]], "sample": True},
            {"input": [[]], "output": [], "sample": False},
        ],
    },
    {
        "slug": "subtree-of-another-tree", "title": "Subtree of Another Tree",
        "difficulty": "E", "topics": ["Tree", "DFS", "Binary Tree"],
        "description": (
            "Given roots `root` and `subRoot`, return `true` if `subRoot` is a subtree "
            "of `root` (a node of `root` and all its descendants match `subRoot`).\n\n"
            "**Example**\n\n```\nInput: root = [3,4,5,1,2], subRoot = [4,1,2]\nOutput: true\n```"
        ),
        "signature": {"function": "isSubtree",
                       "params": [{"name": "root", "type": "TreeNode"}, {"name": "subRoot", "type": "TreeNode"}],
                       "returns": "bool"},
        "reference": '''\
class Solution:
    def isSubtree(self, root, subRoot):
        def same(a, b):
            if not a and not b:
                return True
            if not a or not b or a.val != b.val:
                return False
            return same(a.left, b.left) and same(a.right, b.right)
        if not subRoot:
            return True
        if not root:
            return False
        if same(root, subRoot):
            return True
        return self.isSubtree(root.left, subRoot) or self.isSubtree(root.right, subRoot)
''',
        "tests": [
            {"input": [[3, 4, 5, 1, 2], [4, 1, 2]], "output": True, "sample": True},
            {"input": [[3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]], "output": False, "sample": True},
            {"input": [[1, 2, 3], [3]], "output": True, "sample": False},
        ],
    },
    {
        "slug": "construct-binary-tree-from-preorder-and-inorder-traversal",
        "title": "Construct Binary Tree from Preorder and Inorder Traversal",
        "difficulty": "M", "topics": ["Array", "Hash Table", "Tree", "Binary Tree"],
        "description": (
            "Given `preorder` and `inorder` traversals of a tree with unique values, "
            "reconstruct the tree and return its root (as a level-order array).\n\n"
            "**Example**\n\n```\nInput: preorder = [3,9,20,15,7], inorder = [9,3,15,20,7]\n"
            "Output: [3,9,20,null,null,15,7]\n```"
        ),
        "signature": {"function": "buildTree",
                       "params": [{"name": "preorder", "type": "int[]"}, {"name": "inorder", "type": "int[]"}],
                       "returns": "TreeNode"},
        "reference": '''\
class Solution:
    def buildTree(self, preorder, inorder):
        idx = {v: i for i, v in enumerate(inorder)}
        self.pre = 0
        def build(lo, hi):
            if lo > hi:
                return None
            val = preorder[self.pre]
            self.pre += 1
            node = TreeNode(val)
            mid = idx[val]
            node.left = build(lo, mid - 1)
            node.right = build(mid + 1, hi)
            return node
        return build(0, len(inorder) - 1)
''',
        "tests": [
            {"input": [[3, 9, 20, 15, 7], [9, 3, 15, 20, 7]],
             "output": [3, 9, 20, None, None, 15, 7], "sample": True},
            {"input": [[-1], [-1]], "output": [-1], "sample": True},
            {"input": [[1, 2, 3], [3, 2, 1]], "output": [1, 2, None, 3], "sample": False},
        ],
    },
    {
        "slug": "validate-binary-search-tree", "title": "Validate Binary Search Tree",
        "difficulty": "M", "topics": ["Tree", "DFS", "Binary Search Tree", "Binary Tree"],
        "description": (
            "Given the `root` of a binary tree, return `true` if it is a valid binary "
            "search tree (left subtree values strictly less, right strictly greater, "
            "recursively).\n\n"
            "**Example**\n\n```\nInput: root = [2,1,3]\nOutput: true\n```"
        ),
        "signature": {"function": "isValidBST",
                       "params": [{"name": "root", "type": "TreeNode"}], "returns": "bool"},
        "reference": '''\
class Solution:
    def isValidBST(self, root):
        def valid(node, lo, hi):
            if not node:
                return True
            if not (lo < node.val < hi):
                return False
            return valid(node.left, lo, node.val) and valid(node.right, node.val, hi)
        return valid(root, float('-inf'), float('inf'))
''',
        "tests": [
            {"input": [[2, 1, 3]], "output": True, "sample": True},
            {"input": [[5, 1, 4, None, None, 3, 6]], "output": False, "sample": True},
            {"input": [[1]], "output": True, "sample": False},
        ],
    },
    {
        "slug": "kth-smallest-element-in-a-bst", "title": "Kth Smallest Element in a BST",
        "difficulty": "M", "topics": ["Tree", "DFS", "Binary Search Tree", "Binary Tree"],
        "description": (
            "Given the `root` of a binary search tree and an integer `k`, return the "
            "`k`-th smallest value (1-indexed).\n\n"
            "**Example**\n\n```\nInput: root = [3,1,4,null,2], k = 1\nOutput: 1\n```"
        ),
        "signature": {"function": "kthSmallest",
                       "params": [{"name": "root", "type": "TreeNode"}, {"name": "k", "type": "int"}],
                       "returns": "int"},
        "reference": '''\
class Solution:
    def kthSmallest(self, root, k):
        st = []
        cur = root
        while st or cur:
            while cur:
                st.append(cur)
                cur = cur.left
            cur = st.pop()
            k -= 1
            if k == 0:
                return cur.val
            cur = cur.right
        return -1
''',
        "tests": [
            {"input": [[3, 1, 4, None, 2], 1], "output": 1, "sample": True},
            {"input": [[5, 3, 6, 2, 4, None, None, 1], 3], "output": 3, "sample": True},
            {"input": [[2, 1, 3], 3], "output": 3, "sample": False},
        ],
    },
    {
        "slug": "lowest-common-ancestor-of-a-binary-search-tree",
        "title": "Lowest Common Ancestor of a Binary Search Tree", "difficulty": "M",
        "topics": ["Tree", "DFS", "Binary Search Tree", "Binary Tree"],
        "description": (
            "Given the `root` of a binary search tree and two values `p` and `q` present "
            "in it, return the lowest common ancestor node (returned as the subtree "
            "rooted at that node, in level-order).\n\n"
            "**Example**\n\n```\nInput: root = [6,2,8,0,4,7,9,null,null,3,5], p = 2, q = 8\n"
            "Output: [6,2,8,0,4,7,9,null,null,3,5]\n```"
        ),
        "signature": {"function": "lowestCommonAncestor",
                       "params": [{"name": "root", "type": "TreeNode"},
                                  {"name": "p", "type": "int"}, {"name": "q", "type": "int"}],
                       "returns": "TreeNode"},
        "reference": '''\
class Solution:
    def lowestCommonAncestor(self, root, p, q):
        node = root
        while node:
            if p < node.val and q < node.val:
                node = node.left
            elif p > node.val and q > node.val:
                node = node.right
            else:
                return node
        return None
''',
        "tests": [
            {"input": [[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8],
             "output": [6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], "sample": True},
            {"input": [[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4],
             "output": [2, 0, 4, None, None, 3, 5], "sample": True},
            {"input": [[4, 2, 6, 1, 3], 1, 3], "output": [2, 1, 3], "sample": False},
        ],
    },

    # ── Heap ─────────────────────────────────────────────────────────────────
    {
        "slug": "top-k-frequent-elements", "title": "Top K Frequent Elements",
        "difficulty": "M", "topics": ["Array", "Hash Table", "Heap", "Sorting", "Bucket Sort"],
        "description": (
            "Given an integer array `nums` and an integer `k`, return the `k` most "
            "frequent elements, ordered by descending frequency then ascending value.\n\n"
            "**Example**\n\n```\nInput: nums = [1,1,1,2,2,3], k = 2\nOutput: [1,2]\n```"
        ),
        "signature": {"function": "topKFrequent",
                       "params": [{"name": "nums", "type": "int[]"}, {"name": "k", "type": "int"}],
                       "returns": "int[]"},
        "reference": '''\
class Solution:
    def topKFrequent(self, nums, k):
        from collections import Counter
        count = Counter(nums)
        ordered = sorted(count, key=lambda x: (-count[x], x))
        return ordered[:k]
''',
        "tests": [
            {"input": [[1, 1, 1, 2, 2, 3], 2], "output": [1, 2], "sample": True},
            {"input": [[1], 1], "output": [1], "sample": True},
            {"input": [[4, 4, 4, 5, 5, 6], 2], "output": [4, 5], "sample": False},
        ],
    },
]

# ─────────────────────────────────────────────────────────────────────────────
# DEFERRED Blind 75 problems (not admissible with the current engine):
#   reverse-bits                          unsupported: unsigned 32-bit result overflows int
#   clone-graph                           design: arbitrary graph node, not a pure array function
#   alien-dictionary                      multiple valid topological orders, not uniquely checkable
#   linked-list-cycle (detect cycle)      a cycle cannot be represented as a plain array
#   merge-k-sorted-lists                  unsupported type: ListNode[]
#   group-anagrams                        unsupported type: string[][]
#   word-search-ii                        engine cannot serialize a string[] return value
#   encode-and-decode-strings             design: two coupled functions (encode/decode)
#   serialize-and-deserialize-binary-tree design: two coupled functions
#   implement-trie                        design: stateful class
#   add-and-search-word (WordDictionary)  design: stateful class
#   find-median-from-data-stream          design: stateful class
# ─────────────────────────────────────────────────────────────────────────────
