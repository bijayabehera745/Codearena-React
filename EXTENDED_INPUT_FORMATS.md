# CodeArena - Extended Input Formats Reference

**Updated:** 2026-09-11  
**Status:** All 11 input types now supported

---

## 🎯 Quick Reference

| Type | Function Signature | Input Format | Output | Example |
|------|-------------------|--------------|--------|---------|
| `two_ints` | `solve(a, b)` | `5 10` | scalar | `15` |
| `int` | `solve(n)` | `5` | scalar | `120` |
| `array_int` | `solve(nums)` | `1 2 3 4 5` | scalar/array | `15` or `1 2 3` |
| `array_target` | `solve(nums, t)` | `2 7 11\|9` | scalar/array | `0 1` |
| `two_arrays` | `solve(a, b)` | `1 3 5\|2 4 6` | scalar/array | `1 2 3 4 5 6` |
| `string` | `solve(s)` | `hello` | scalar/string | `5` or `olleh` |
| **`two_strings`** | `solve(a, b)` | `hello\|world` | scalar/string | `helloworld` |
| **`matrix`** | `solve(mat)` | `1 2\|3 4\|5 6` | matrix | `1 3 5` or row-by-row |
| **`linked_list`** | `solve(head)` | `1 2 3 4 5` | list | `1 2 3 4 5` |
| **`tree`** | `solve(root)` | `1 2 3 -1 -1 4 5` | tree | `1 2 3 -1 -1 4 5` |
| **`graph`** | `solve(n, adj)` | `3 2\n0 1\n1 2` | scalar | `3` |

*(New types marked in **bold**)*

---

## 📚 Extended Types (New)

### 🔤 Type 7: `two_strings`

**Description:** Two string inputs separated by pipe  
**Use Cases:** String comparison, anagram check, substring problems, merge strings

#### Function Signatures

**Python**
```python
class Solution:
    def solve(self, s1: str, s2: str) -> str:
        return s1 + s2
```

**C++**
```cpp
class Solution {
public:
    string solve(string a, string b) {
        return a + b;
    }
};
```

**Java**
```java
class Solution {
    public String solve(String s1, String s2) {
        return s1 + s2;
    }
}
```

#### Test Case Format
```
hello|world
```
*(Two strings separated by pipe `|`)*

#### Expected Output
```
helloworld
```

#### Example Problems
- **Concatenate Strings:** Merge two strings
- **Anagram Check:** Return 1 if anagram, 0 otherwise
- **Common Prefix:** Find longest common prefix
- **Merge Strings Alternately:** Interleave characters
- **Is Subsequence:** Check if s1 is subsequence of s2
- **Isomorphic Strings:** Check if one-to-one character mapping exists

---

### 📊 Type 8: `matrix`

**Description:** 2D array of integers  
**Use Cases:** Matrix problems, DP on grids, rotation, search in matrix

#### Function Signatures

**Python**
```python
class Solution:
    def solve(self, matrix: list[list[int]]) -> int:
        # Can return scalar or matrix
        return len(matrix)
    
    # For matrix output:
    def solve(self, matrix: list[list[int]]) -> list[list[int]]:
        return [[1, 2], [3, 4]]
```

**C++**
```cpp
class Solution {
public:
    int solve(vector<vector<int>>& matrix) {
        return matrix.size();
    }
    
    // For matrix output:
    vector<vector<int>> solve(vector<vector<int>>& matrix) {
        return {{1, 2}, {3, 4}};
    }
};
```

**Java**
```java
class Solution {
    public int solve(int[][] matrix) {
        return matrix.length;
    }
    
    // For matrix output:
    public int[][] solve(int[][] matrix) {
        return new int[][]{{1, 2}, {3, 4}};
    }
}
```

#### Test Case Input Format
```
1 2 3|4 5 6|7 8 9
```
*(Rows separated by `|`, cells space-separated)*

**Parsed as:**
```
[[1, 2, 3],
 [4, 5, 6],
 [7, 8, 9]]
```

#### Expected Output (if returning scalar)
```
45
```

#### Expected Output (if returning matrix)
```
1 2 3
4 5 6
7 8 9
```
*(Each row on separate line, space-separated)*

#### Example Problems
- **Matrix Sum:** Return sum of all elements
- **Rotate Matrix:** Rotate 90 degrees clockwise
- **Search Matrix:** Binary search in 2D sorted matrix
- **Spiral Order:** Return elements in spiral order
- **Set Matrix Zeros:** Set rows/cols to zero if element is zero
- **Maximal Rectangle:** Find max rectangle of 1s
- **Valid Sudoku:** Check if Sudoku is valid
- **Number of Islands:** Count islands in grid (1=land, 0=water)

---

### 🔗 Type 9: `linked_list`

**Description:** Linked list represented as space-separated integers  
**Use Cases:** Linked list manipulation, cycle detection, merging

#### Function Signatures

**Python**
```python
class Solution:
    def solve(self, head: ListNode) -> ListNode:
        # ListNode is auto-generated:
        # class ListNode:
        #     def __init__(self, val=0, next=None):
        #         self.val = val
        #         self.next = next
        return head
```

**C++**
```cpp
struct ListNode {
    int val;
    ListNode* next;
    ListNode(int x = 0, ListNode* n = nullptr) : val(x), next(n) {}
};

class Solution {
public:
    ListNode* solve(ListNode* head) {
        return head;
    }
};
```

**Java**
```java
class ListNode {
    int val;
    ListNode next;
    ListNode(int x) { val = x; }
}

class Solution {
    public ListNode solve(ListNode head) {
        return head;
    }
}
```

#### Test Case Input Format
```
1 2 3 4 5
```
*(Space-separated integers, creates linked list)*

**Parsed as:**
```
1 -> 2 -> 3 -> 4 -> 5 -> null
```

#### Expected Output
```
1 2 3 4 5
```
*(Space-separated values if returning ListNode)*

#### Example Problems
- **Reverse Linked List:** Reverse in-place or recursively
- **Merge Two Lists:** Merge two sorted linked lists
- **Detect Cycle:** Check if cycle exists (return bool)
- **Remove Nth Node:** Remove nth node from end
- **Palindrome Check:** Check if linked list is palindrome
- **Reorder List:** Reorder as L1 -> Ln -> L2 -> Ln-1
- **Swap Pairs:** Swap adjacent nodes
- **Remove Duplicates:** Remove duplicate values

---

### 🌳 Type 10: `tree`

**Description:** Binary tree in level-order format (−1 = null)  
**Use Cases:** Tree traversal, BST problems, path sum, tree construction

#### Function Signatures

**Python**
```python
class Solution:
    def solve(self, root: TreeNode) -> int:
        # TreeNode is auto-generated:
        # class TreeNode:
        #     def __init__(self, val=0, left=None, right=None):
        #         self.val = val
        #         self.left = left
        #         self.right = right
        return root.val if root else 0
```

**C++**
```cpp
struct TreeNode {
    int val;
    TreeNode* left;
    TreeNode* right;
    TreeNode(int x = 0, TreeNode* l = nullptr, TreeNode* r = nullptr)
        : val(x), left(l), right(r) {}
};

class Solution {
public:
    int solve(TreeNode* root) {
        return root ? root->val : 0;
    }
};
```

**Java**
```java
class TreeNode {
    int val;
    TreeNode left;
    TreeNode right;
    TreeNode(int x) { val = x; }
}

class Solution {
    public int solve(TreeNode root) {
        return root != null ? root.val : 0;
    }
}
```

#### Test Case Input Format
```
3 9 20 -1 -1 15 7
```
*(Level-order, -1 = null node)*

**Parsed as:**
```
       3
      / \
     9   20
        /  \
       15   7
```

#### Expected Output (if returning scalar)
```
3
```

#### Expected Output (if returning tree)
```
3 9 20 -1 -1 15 7
```
*(Level-order format)*

#### Example Problems
- **Maximum Depth:** Find height of tree
- **Inorder Traversal:** Return inorder as array
- **Path Sum:** Find if path exists with target sum
- **Lowest Common Ancestor:** Find LCA of two nodes
- **Validate BST:** Check if tree is valid BST
- **Serialize/Deserialize:** Convert to/from string
- **Binary Tree Paths:** Find all root-to-leaf paths
- **Symmetric Tree:** Check if tree is mirror image
- **Balanced Tree:** Check if heights differ by ≤1

---

### 🔀 Type 11: `graph`

**Description:** Graph as adjacency list (undirected, 0-indexed)  
**Use Cases:** Graph traversal, connectivity, shortest path, components

#### Function Signatures

**Python**
```python
class Solution:
    def solve(self, n: int, adj: list[list[int]]) -> int:
        # n = number of nodes (0 to n-1)
        # adj[u] = list of adjacent nodes to u
        return n
```

**C++**
```cpp
class Solution {
public:
    int solve(int n, vector<vector<int>>& adj) {
        // adj[u] contains all neighbors of node u
        return n;
    }
};
```

**Java**
```java
class Solution {
    public int solve(int n, List<List<Integer>> adj) {
        return n;
    }
}
```

#### Test Case Input Format
```
4 5
0 1
0 2
1 2
2 3
3 0
```

*(Line 1: `n_nodes n_edges`)*  
*(Next n_edges lines: `u v` pairs)*

**Parsed as:**
```
n = 4, adj = [
    [1, 2, 3],  // node 0 → [1, 2, 3]
    [0, 2],     // node 1 → [0, 2]
    [0, 1, 3],  // node 2 → [0, 1, 3]
    [2, 0]      // node 3 → [2, 0]
]
```

#### Expected Output
```
1
```
*(Example: return number of connected components)*

#### Example Problems
- **Number of Connected Components:** Count components
- **Valid Tree:** Check if n nodes, n-1 edges form tree
- **Topological Sort:** Return topological ordering (for DAG)
- **DFS/BFS:** Return nodes in DFS or BFS order
- **Detect Cycle:** Check if undirected graph has cycle
- **Bipartite:** Check if graph is 2-colorable
- **Shortest Path:** BFS shortest path between nodes
- **All Paths:** Find all paths from source to dest

---

## 📊 Problem Coverage Update

| Input Type | LeetCode Coverage | Difficulty | Est. Problems |
|-----------|-------------------|-----------|--------------|
| `two_ints` | ~5% | Easy-Medium | 100 |
| `int` | ~15% | Easy-Hard | 300 |
| `array_int` | ~40% | Easy-Hard | 800 |
| `array_target` | ~20% | Easy-Medium | 400 |
| `two_arrays` | ~10% | Medium-Hard | 200 |
| `string` | ~10% | Easy-Hard | 200 |
| **`two_strings`** | ~2% | Easy-Medium | **40** |
| **`matrix`** | ~8% | Medium-Hard | **160** |
| **`linked_list`** | ~10% | Medium-Hard | **200** |
| **`tree`** | ~15% | Medium-Hard | **300** |
| **`graph`** | ~5% | Hard | **100** |

**New Total: ~2700+ compatible problems** (↑ 35% increase)

---

## 🔧 Adding Test Cases

### Database Insert Examples

```sql
-- two_strings (Concatenate)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (101, 'hello|world', 'helloworld', false);

-- matrix (Sum all elements)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (102, '1 2 3|4 5 6|7 8 9', '45', false);

-- linked_list (Reverse)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (103, '1 2 3 4 5', '5 4 3 2 1', false);

-- tree (Max Depth)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (104, '3 9 20 -1 -1 15 7', '3', false);

-- graph (Connected Components)
INSERT INTO judge_testcases (problem_id, input_data, expected_output, is_hidden)
VALUES (105, '4 5\n0 1\n0 2\n1 2\n2 3\n3 0', '1', false);
```

---

## ⚡ Implementation Notes

### Python
- ListNode and TreeNode helper classes are **auto-injected** into the execution environment
- Build functions: `_build_list(vals)`, `_build_tree(vals)` generate structures
- Serialize functions: `_serialize_list(head)`, `_serialize_tree(root)` convert back to string
- Matrix output: auto-formats as row-by-row with newlines

### C++
- Helper structs included in header: `ListNode`, `TreeNode`
- Build functions: `buildList()`, `buildTree()`
- Print functions: `printList()`, `printTree()`
- Compile with `-std=c++17 -O2`

### Java
- Helper classes defined inside `Main` class
- Build methods: `build()` for ListNode, `build()` for TreeNode (overloaded)
- Print methods: `print()` for both types (overloaded)

---

## 🚀 Migration & Deployment

1. **Apply Migration:**
   ```bash
   python manage.py migrate judge 0008_alter_problem_input_type
   ```

2. **Verify Support:**
   ```python
   from judge.models import Problem
   print([choice[0] for choice in Problem.INPUT_TYPE_CHOICES])
   # ['two_ints', 'array_int', ..., 'graph']
   ```

3. **Test Execution:**
   - Each input type tested with sample problem before production
   - Docker images already support all required libraries
   - Python: uses stdlib only (no extra deps)

---

## 📋 Next Steps

1. **Create Problem Fixtures** with new input types
2. **Load Test Data** into database
3. **Create Frontend Problem List** with diverse types
4. **Test UI Components** ensure they render correctly
5. **Performance Tune** if needed (large matrices/graphs)

---

## 🎓 Creating Problems with New Types

### Template: Matrix Problem

```python
# Problem: Rotate Matrix 90 Degrees Clockwise
# Input Type: matrix
# Test Case Input:
# 1 2 3|4 5 6|7 8 9
# 
# Test Case Output (row by row):
# 7 4 1
# 8 5 2
# 9 6 3

class Solution:
    def solve(self, matrix: list[list[int]]) -> list[list[int]]:
        n = len(matrix)
        # Transpose then reverse each row
        for i in range(n):
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:
            row.reverse()
        return matrix
```

### Template: Tree Problem

```python
# Problem: Maximum Depth (Height) of Tree
# Input Type: tree
# Test Case Input:
# 3 9 20 -1 -1 15 7
# 
# Test Case Output:
# 3

class Solution:
    def solve(self, root: TreeNode) -> int:
        if not root:
            return 0
        return 1 + max(self.solve(root.left), self.solve(root.right))
```

### Template: Graph Problem

```python
# Problem: Number of Connected Components
# Input Type: graph
# Test Case Input:
# 5 4
# 0 1
# 1 2
# 3 4
# (two components: {0,1,2} and {3,4})
# 
# Test Case Output:
# 2

class Solution:
    def solve(self, n: int, adj: list[list[int]]) -> int:
        visited = [False] * n
        count = 0
        
        def dfs(node):
            visited[node] = True
            for neighbor in adj[node]:
                if not visited[neighbor]:
                    dfs(neighbor)
        
        for i in range(n):
            if not visited[i]:
                dfs(i)
                count += 1
        
        return count
```

---

**Ready to create problem fixtures!** ✅

See [PROJECT_ANALYSIS.md](PROJECT_ANALYSIS.md) for implementation details.
