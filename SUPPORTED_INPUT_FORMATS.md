# CodeArena - Supported Input Formats Reference

**Last Updated:** 2026-09-11  
**Purpose:** Guide for curating problems that match the judge's input type system

---

## 📋 Overview

The CodeArena judge supports **6 input types** across **3 languages** (Python, C++, Java). Each input type defines:
1. How test case input is parsed
2. What function signature users must implement
3. What output format is expected

---

## 🔢 Input Type 1: `two_ints`

**Description:** Two integer arguments  
**Use Cases:** Basic math operations, GCD, LCM, power calculations, coordinate problems

### Function Signatures

#### Python
```python
class Solution:
    def solve(self, a: int, b: int) -> int:
        # Your code here
        pass
```

#### C++
```cpp
class Solution {
public:
    int solve(int a, int b) {
        // Your code here
        return 0;
    }
};
```

#### Java
```java
class Solution {
    public int solve(int x, int y) {
        // Your code here
        return 0;
    }
}
```

### Test Case Input Format
```
5 10
```
*(Space-separated integers on a single line)*

### Test Case Expected Output
```
15
```
*(Single integer or value)*

### Example Problems
- **Add Two Numbers:** Given `a` and `b`, return `a + b`
- **GCD:** Find greatest common divisor of two numbers
- **Power:** Calculate `a^b`
- **Distance:** Calculate Manhattan distance between two points
- **Modulo:** Return `a % b`

---

## 🔢 Input Type 2: `int`

**Description:** Single integer argument  
**Use Cases:** Factorial, Fibonacci, prime check, digit sum, number theory

### Function Signatures

#### Python
```python
class Solution:
    def solve(self, n: int) -> int:
        # Your code here
        pass
```

#### C++
```cpp
class Solution {
public:
    int solve(int n) {
        // Your code here
        return 0;
    }
};
```

#### Java
```java
class Solution {
    public int solve(int n) {
        // Your code here
        return 0;
    }
}
```

### Test Case Input Format
```
5
```
*(Single integer)*

### Test Case Expected Output
```
120
```
*(Single value)*

### Example Problems
- **Factorial:** Calculate `n!`
- **Fibonacci:** Return the nth Fibonacci number
- **Is Prime:** Return 1 if prime, 0 otherwise
- **Sum of Digits:** Sum all digits in `n`
- **Reverse Number:** Reverse the digits of `n`
- **Count Bits:** Count number of 1s in binary representation

---

## 📊 Input Type 3: `array_int`

**Description:** Array of integers  
**Use Cases:** Array manipulation, sorting, searching, max/min, sum problems

### Function Signatures

#### Python
```python
class Solution:
    def solve(self, nums: list[int]) -> int:
        # Can also return list[int]
        pass
```

#### C++
```cpp
class Solution {
public:
    int solve(vector<int>& nums) {
        // Your code here
        return 0;
    }
};
```

#### Java
```java
class Solution {
    public int solve(int[] nums) {
        // Can also return int[]
        return 0;
    }
}
```

### Test Case Input Format
```
1 2 3 4 5
```
*(Space-separated integers on a single line)*

### Test Case Expected Output
```
15
```
*(Single value OR space-separated array)*

**Note:** If returning an array in Python:
```python
return [1, 2, 3]  # Output: "1 2 3"
```

### Example Problems
- **Array Sum:** Return sum of all elements
- **Find Maximum:** Return largest element
- **Count Even Numbers:** Count how many even numbers exist
- **Sort Array:** Return sorted array
- **Remove Duplicates:** Return array with unique elements
- **Find Missing Number:** Array 1 to n with one missing, find it
- **Rotate Array:** Rotate array by k positions
- **Product Except Self:** For each index, return product of all other elements

---

## 🎯 Input Type 4: `array_target`

**Description:** Array of integers + target integer  
**Use Cases:** Two-sum, search problems, subset sum, pair finding

### Function Signatures

#### Python
```python
class Solution:
    def solve(self, nums: list[int], target: int) -> int:
        # Can return int, list[int], or bool
        pass
```

#### C++
```cpp
class Solution {
public:
    int solve(vector<int>& nums, int target) {
        // Your code here
        return 0;
    }
};
```

#### Java
```java
class Solution {
    public int solve(int[] nums, int target) {
        // Your code here
        return 0;
    }
}
```

### Test Case Input Format
```
2 7 11 15|9
```
*(Array on first line, target on second line, separated by `|`)*

**Internal format (after parsing):**
```
2 7 11 15
9
```

### Test Case Expected Output
```
0 1
```
*(Indices of the two numbers OR single value)*

### Example Problems
- **Two Sum:** Return indices of two numbers that add to target
- **Binary Search:** Return index of target in sorted array (or -1)
- **Count Occurrences:** Count how many times target appears
- **Search Insert Position:** Return index where target should be inserted
- **Find Peak Element:** Find any peak element index
- **Subarray Sum Equals K:** Count subarrays with sum = target

---

## 🔀 Input Type 5: `two_arrays`

**Description:** Two arrays of integers  
**Use Cases:** Merge operations, intersection, union, comparison

### Function Signatures

#### Python
```python
class Solution:
    def solve(self, arr1: list[int], arr2: list[int]) -> int:
        # Can return int or list[int]
        pass
```

#### C++
```cpp
class Solution {
public:
    int solve(vector<int>& a, vector<int>& b) {
        // Your code here
        return 0;
    }
};
```

#### Java
```java
class Solution {
    public int solve(int[] x, int[] y) {
        // Your code here
        return 0;
    }
}
```

### Test Case Input Format
```
1 3 5 7|2 4 6 8
```
*(Two arrays separated by `|`)*

**Internal format (after parsing):**
```
1 3 5 7
2 4 6 8
```

### Test Case Expected Output
```
1 2 3 4 5 6 7 8
```
*(Merged/processed result)*

### Example Problems
- **Merge Sorted Arrays:** Merge two sorted arrays into one
- **Intersection:** Find common elements
- **Union:** Find all unique elements from both arrays
- **Median of Two Sorted Arrays:** Find median when combined
- **Array Difference:** Elements in arr1 but not in arr2
- **Compare Arrays:** Return 1 if equal, 0 otherwise

---

## 📝 Input Type 6: `string`

**Description:** Single string input  
**Use Cases:** String manipulation, palindrome, reversal, pattern matching

### Function Signatures

#### Python
```python
class Solution:
    def solve(self, s: str) -> str:
        # Can return str, int, or bool
        pass
```

#### C++
```cpp
class Solution {
public:
    string solve(string s) {
        // Your code here
        return "";
    }
};
```

#### Java
```java
class Solution {
    public String solve(String s) {
        // Your code here
        return "";
    }
}
```

### Test Case Input Format
```
hello
```
*(Single line string)*

### Test Case Expected Output
```
olleh
```
*(String or integer)*

### Example Problems
- **Reverse String:** Return reversed string
- **Is Palindrome:** Return 1 if palindrome, 0 otherwise
- **Count Vowels:** Count vowel characters
- **Remove Spaces:** Return string without spaces
- **Longest Word:** Find length of longest word
- **Anagram Check:** Return 1 if anagram, 0 otherwise (need 2 strings - see limitation below)
- **Valid Parentheses:** Check if brackets are balanced
- **First Unique Character:** Return index of first non-repeating char

---

## ⚠️ Current Limitations

### What's NOT Supported (But Could Be Added)

1. **Multiple Strings**
   - Two strings for anagram/substring comparison
   - **Workaround:** Use pipe separator like `hello|world` and split in solution

2. **2D Arrays / Matrix**
   - Grid problems, matrix rotation, DFS/BFS on grid
   - **Workaround:** Flatten to 1D or use pipe-separated rows

3. **Linked List**
   - Reverse linked list, detect cycle
   - **Requires:** New input type with node structure

4. **Tree/Graph**
   - Tree traversal, graph shortest path
   - **Requires:** Serialized format (level-order array, adjacency list)

5. **Mixed Types**
   - String + integer (e.g., repeat string N times)
   - Array of strings
   - **Workaround:** Encode in single string

6. **Float/Double**
   - All numeric types are integers only
   - **Workaround:** Scale to integers (e.g., 3.14 → 314)

---

## 📊 Problem Coverage Matrix

| Input Type | LeetCode Coverage | Difficulty Range | Estimated Problems |
|------------|-------------------|------------------|-------------------|
| `two_ints` | ~5% | Easy-Medium | 100+ |
| `int` | ~15% | Easy-Hard | 300+ |
| `array_int` | ~40% | Easy-Hard | 800+ |
| `array_target` | ~20% | Easy-Medium | 400+ |
| `two_arrays` | ~10% | Medium-Hard | 200+ |
| `string` | ~10% | Easy-Hard | 200+ |

**Total Compatible Problems:** ~2000+ from LeetCode dataset

---

## 🎯 Problem Curation Guidelines

### ✅ Good Fit Problems

1. **Array Manipulation**
   - Two Sum, Three Sum (use `array_target`)
   - Find duplicates, Remove duplicates
   - Rotate array, Reverse array

2. **Math & Number Theory**
   - Prime numbers, Factorials (use `int`)
   - GCD, LCM (use `two_ints`)
   - Digit manipulation

3. **String Processing**
   - Palindrome checks
   - String reversal
   - Character counting

4. **Sorting & Searching**
   - Binary search variants
   - Merge sorted arrays
   - Find kth largest element

5. **Sliding Window** (1D arrays)
   - Maximum subarray sum
   - Longest substring without repeating chars (encode as array)

### ❌ Poor Fit Problems (Need New Input Types)

1. **Graph/Tree** - Requires adjacency list or tree node structure
2. **Dynamic Programming (2D)** - Needs matrix input
3. **Linked List** - Needs node structure
4. **Object-Oriented Design** - Needs class instantiation
5. **Multi-Test Case** - Current system runs one test per submission

---

## 🔧 Adding Test Cases

### Format for Database

For `array_target` and `two_arrays`, use pipe `|` separator in the `input_data` field:

```sql
-- array_target example (Two Sum)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (1, '2 7 11 15|9', '0 1', false);

-- two_arrays example (Merge Sorted)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (2, '1 3 5|2 4 6', '1 2 3 4 5 6', true);

-- array_int example (Array Sum)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (3, '1 2 3 4 5', '15', false);

-- string example (Reverse String)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (4, 'hello', 'olleh', false);
```

---

## 📝 Template Examples for Each Type

### Python Templates

```python
# two_ints
class Solution:
    def solve(self, a: int, b: int) -> int:
        return a + b

# int
class Solution:
    def solve(self, n: int) -> int:
        return n * n

# array_int
class Solution:
    def solve(self, nums: list[int]) -> int:
        return sum(nums)

# array_target
class Solution:
    def solve(self, nums: list[int], target: int) -> list[int]:
        # Return indices
        return [0, 1]

# two_arrays
class Solution:
    def solve(self, arr1: list[int], arr2: list[int]) -> list[int]:
        return sorted(arr1 + arr2)

# string
class Solution:
    def solve(self, s: str) -> str:
        return s[::-1]
```

---

## 🚀 Extending the Judge (Future)

To support more problem types, add these input types to [models.py](judge/models.py):

```python
INPUT_TYPE_CHOICES = [
    # Existing
    ('two_ints', 'Two Integers (a, b)'),
    ('array_int', 'Array of Integers'),
    ('two_arrays', 'Two Arrays of Integers'),
    ('string', 'Single String'),
    ('int', 'Single Integer'),
    ('array_target', 'Array + Target Integer'),
    
    # Proposed additions
    ('matrix', 'Matrix (2D Array)'),
    ('two_strings', 'Two Strings'),
    ('array_string', 'Array of Strings'),
    ('linked_list', 'Linked List (serialized)'),
    ('tree', 'Binary Tree (level-order)'),
    ('graph', 'Graph (adjacency list)'),
]
```

Then implement wrappers in [tasks.py](judge/tasks.py).

---

## 📞 Questions?

If you encounter a problem that doesn't fit any input type:
1. Check if you can encode it into an existing type
2. Simplify the problem constraints
3. Request a new input type in the roadmap

**Contact:** See PROJECT_ANALYSIS.md for architecture details
