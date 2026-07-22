# Binary Tree Notes

## Core Tree Recursion Rule

For tree recursion, always define the helper contract before coding:

```text
What does this function return?
What is the base case?
What do I get from the left and right child?
How do I combine those answers?
Do I need to check/update something at every node?
```

A common DFS shape:

```python
def dfs(node):
    if not node:
        return BASE_VALUE

    left = dfs(node.left)
    right = dfs(node.right)

    # check/update using node, left, right

    return SOMETHING_PARENT_NEEDS
```

Key distinction:

```text
Return value = what the parent needs from this node.
Check/update = what the global answer needs while visiting this node.
```

---

## 226. Invert Binary Tree

### Key idea

Swap the left and right child of every node, including the root.

### Recursive template

```python
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if not root:
            return None

        root.left, root.right = root.right, root.left

        self.invertTree(root.left)
        self.invertTree(root.right)

        return root
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 104. Maximum Depth of Binary Tree

### Key idea

Define exactly what the function returns, then trust recursive calls to return that same thing for smaller inputs.

```text
maxDepth(node) returns the depth of the tree rooted at node.
```

### Template

```python
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0

        left = self.maxDepth(root.left)
        right = self.maxDepth(root.right)

        return 1 + max(left, right)
```

### Mental model

```text
Depth of current node = 1 + max(left depth, right depth)
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 543. Diameter of Binary Tree

### Key idea

The diameter might not pass through the root.

At each node:

```text
diameter through this node = left_depth + right_depth
```

But the helper should return depth upward.

### Important distinction

```text
Update global answer with left + right.
Return 1 + max(left, right) to the parent.
```

A node can send only one branch upward to its parent, but the diameter at that node can use both branches.

### Template

```python
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        self.best = 0

        def depth(node):
            if not node:
                return 0

            left = depth(node.left)
            right = depth(node.right)

            self.best = max(self.best, left + right)

            return 1 + max(left, right)

        depth(root)
        return self.best
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 110. Balanced Binary Tree

### Key idea

A tree is balanced only if every node has left and right subtree heights differing by at most 1.

If a condition must be true at every node, check it inside the helper while visiting every node.

### Member-variable version

```python
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        self.balanced = True

        def dfs(node):
            if not node:
                return 0

            left = dfs(node.left)
            right = dfs(node.right)

            if abs(left - right) > 1:
                self.balanced = False

            return 1 + max(left, right)

        dfs(root)
        return self.balanced
```

### Sentinel `-1` version

```python
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def dfs(node):
            if not node:
                return 0

            left = dfs(node.left)
            if left == -1:
                return -1

            right = dfs(node.right)
            if right == -1:
                return -1

            if abs(left - right) > 1:
                return -1

            return 1 + max(left, right)

        return dfs(root) != -1
```

### Helper contract

```text
dfs(node) returns height if balanced.
dfs(node) returns -1 if unbalanced.
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 100. Same Tree

### Key idea

Two trees are the same if:

```text
1. Both nodes are None, or
2. Both nodes exist, values match, left subtrees match, and right subtrees match.
```

### Template

```python
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        if not p and not q:
            return True

        if not p or not q:
            return False

        if p.val != q.val:
            return False

        return (
            self.isSameTree(p.left, q.left)
            and self.isSameTree(p.right, q.right)
        )
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 572. Subtree of Another Tree

### Key idea

Use the logic from Same Tree, but search every possible starting node in `root`.

There are two pieces:

```text
sameTree(p, q): are these two trees exactly equal?
dfs(node): does subRoot start anywhere in this tree?
```

Since `subRoot` only has to match at one node, this is an existential search:

```text
Check current node.
If not found, search left OR right.
```

### Template

```python
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        if not subRoot:
            return True

        if not root:
            return False

        def sameTree(p, q):
            if not p and not q:
                return True

            if not p or not q:
                return False

            if p.val != q.val:
                return False

            return sameTree(p.left, q.left) and sameTree(p.right, q.right)

        if sameTree(root, subRoot):
            return True

        return (
            self.isSubtree(root.left, subRoot)
            or self.isSubtree(root.right, subRoot)
        )
```

### Complexity

```text
time: O(n * m) worst case
space: O(h)
```

This is the standard interview solution. Faster serialization/hash versions exist, but this is the clean version to lead with.

---

## 235. Lowest Common Ancestor of a BST

### Key idea

Use the BST invariant:

```text
left subtree values < root.val < right subtree values
```

For two nodes `p` and `q`:

```text
If both are smaller than root, LCA is left.
If both are larger than root, LCA is right.
If root is between them, root is the split point and therefore the LCA.
```

### Iterative version

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        low = min(p.val, q.val)
        high = max(p.val, q.val)

        while root:
            if low <= root.val <= high:
                return root
            elif root.val < low:
                root = root.right
            else:
                root = root.left
```

### Complexity

```text
time: O(h)
iterative space: O(1)
recursive space: O(h)
```

Iterative is often better when you are just following one path down the tree.

---

## 102. Binary Tree Level Order Traversal

### Key idea

Can use BFS with a queue or DFS with level tracking.

BFS matches the problem wording because it processes one level at a time.

### BFS template

```python
from collections import deque

class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []

        res = []
        q = deque([root])

        while q:
            level = []

            for _ in range(len(q)):
                node = q.popleft()
                level.append(node.val)

                if node.left:
                    q.append(node.left)

                if node.right:
                    q.append(node.right)

            res.append(level)

        return res
```

### DFS with level tracking

```python
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        res = []

        def dfs(node, level):
            if not node:
                return

            if level == len(res):
                res.append([])

            res[level].append(node.val)

            dfs(node.left, level + 1)
            dfs(node.right, level + 1)

        dfs(root, 0)
        return res
```

### Complexity

```text
time: O(n)
BFS space: O(width)
DFS space: O(height)
```

---

## 199. Binary Tree Right Side View

### Key idea

Return the rightmost node at each level.

### BFS approach

Process level by level and take the last node in each level.

```python
from collections import deque

class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        if not root:
            return []

        res = []
        q = deque([root])

        while q:
            level_size = len(q)

            for i in range(level_size):
                node = q.popleft()

                if i == level_size - 1:
                    res.append(node.val)

                if node.left:
                    q.append(node.left)

                if node.right:
                    q.append(node.right)

        return res
```

### DFS right-first approach

Go right before left. The first node seen at each level is the visible node.

```python
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        res = []

        def dfs(node, level):
            if not node:
                return

            if level == len(res):
                res.append(node.val)

            dfs(node.right, level + 1)
            dfs(node.left, level + 1)

        dfs(root, 0)
        return res
```

### Deque note

For BFS, use:

```python
q.popleft()
```

not:

```python
q.pop()
```

`popleft()` preserves queue order.

### Complexity

```text
time: O(n)
BFS space: O(width)
DFS space: O(height)
```

---

## 1448. Count Good Nodes in a Binary Tree

### Key idea

Carry the maximum value seen so far along the root-to-current-node path.

A node is good if:

```text
node.val >= max value previously seen on path
```

### Template

```python
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        self.count = 0

        def dfs(node, curr_max):
            if not node:
                return

            if node.val >= curr_max:
                self.count += 1

            curr_max = max(curr_max, node.val)

            dfs(node.left, curr_max)
            dfs(node.right, curr_max)

        dfs(root, root.val)
        return self.count
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 98. Validate Binary Search Tree

### Key idea

Use a bounded helper.

Each node must satisfy:

```text
min_val < node.val < max_val
```

For the left subtree, the current node becomes the upper bound.
For the right subtree, the current node becomes the lower bound.

### Template

```python
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def isBounded(node, min_val, max_val):
            if not node:
                return True

            if node.val <= min_val or node.val >= max_val:
                return False

            return (
                isBounded(node.left, min_val, node.val)
                and isBounded(node.right, node.val, max_val)
            )

        return isBounded(root, float("-inf"), float("inf"))
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 230. Kth Smallest Element in a BST

### Key idea

Inorder traversal of a BST gives values in sorted order.

So the kth node visited in inorder is the kth smallest.

### Template

```python
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        self.count = 0
        self.ans = None

        def inorder(node):
            if not node or self.ans is not None:
                return

            inorder(node.left)

            self.count += 1
            if self.count == k:
                self.ans = node.val
                return

            inorder(node.right)

        inorder(root)
        return self.ans
```

### Traversal order note

Every DFS has three possible action spots:

```python
def dfs(node):
    if not node:
        return

    # spot 1: before children

    dfs(node.left)

    # spot 2: between left and right

    dfs(node.right)

    # spot 3: after children
```

### Preorder

```text
node -> left -> right
```

Action before children.

### Inorder

```text
left -> node -> right
```

Action between left and right. For a BST, inorder gives sorted order.

### Postorder

```text
left -> right -> node
```

Action after both children. Useful when the parent needs information from both children first.

### Complexity

```text
time: O(h + k) if stopping early
space: O(h)
```

Worst case time is `O(n)`.

---

## 105. Construct Binary Tree from Preorder and Inorder Traversal

### Key idea

```text
preorder gives roots
inorder gives left/right subtree boundaries
```

Preorder:

```text
root -> left -> right
```

Inorder:

```text
left -> root -> right
```

So:

```text
1. Take the next preorder value as the root.
2. Find that root in inorder.
3. Everything left of it in inorder is the left subtree.
4. Everything right of it in inorder is the right subtree.
```

Use a helper that narrows the building scope each time.

### Helper contract

```text
build(left, right) constructs the subtree whose nodes appear in inorder[left:right+1].
```

### Template

```python
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        pre_i = 0
        inorder_index = {val: i for i, val in enumerate(inorder)}

        def build(left, right):
            nonlocal pre_i

            if left > right:
                return None

            val = preorder[pre_i]
            pre_i += 1

            root = TreeNode(val)
            mid = inorder_index[val]

            root.left = build(left, mid - 1)
            root.right = build(mid + 1, right)

            return root

        return build(0, len(inorder) - 1)
```

### `nonlocal` note

Use `nonlocal` when a nested helper needs to modify a variable from the outer function.

Use `self` when the state belongs to the object or must be shared across methods.

### Complexity

```text
time: O(n)
space: O(n)
```

---

## 124. Binary Tree Maximum Path Sum

### Key idea

Separate:

```text
1. Maximum path found at/through this node.
2. Maximum path this node can pass upward to its parent.
```

A global path can use both children:

```text
left + node + right
```

But the return value to the parent can only use one side:

```text
node + max(left, right)
```

A path cannot fork upward.

### Helper contract

```text
dfs(node) returns the maximum one-sided gain starting at node and going downward.
```

### Template

```python
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        self.best = float("-inf")

        def dfs(node):
            if not node:
                return 0

            left = max(dfs(node.left), 0)
            right = max(dfs(node.right), 0)

            self.best = max(self.best, node.val + left + right)

            return node.val + max(left, right)

        dfs(root)
        return self.best
```

### Mental model

```text
Global update can use both branches.
Return upward can use only one branch.
Ignore negative branches with max(child_gain, 0).
```

### Complexity

```text
time: O(n)
space: O(h)
```

---

## 297. Serialize and Deserialize Binary Tree

### Key idea

A normal preorder traversal is not enough to uniquely reconstruct a general binary tree.

Preorder becomes unique if we mark null children.

Use a delimiter like `,` because values can be negative or multi-digit.

### Example

Tree:

```text
    1
   /
  2
```

Preorder with null markers:

```text
1,2,#,#,#
```

The `#` markers preserve tree shape.

### Serialize template

```python
class Codec:

    def serialize(self, root):
        vals = []

        def preorder(node):
            if not node:
                vals.append("#")
                return

            vals.append(str(node.val))
            preorder(node.left)
            preorder(node.right)

        preorder(root)
        return ",".join(vals)
```

### Deserialize template

```python
class Codec:

    def deserialize(self, data):
        vals = data.split(",")
        i = 0

        def build():
            nonlocal i

            val = vals[i]
            i += 1

            if val == "#":
                return None

            node = TreeNode(int(val))
            node.left = build()
            node.right = build()

            return node

        return build()
```

### Why one moving index?

In preorder with null markers, the left subtree can take a variable number of tokens, so the right child is not always at `i + 2`.

Use one shared pointer that moves forward as tokens are consumed.

### `.split()` note

```python
vals = data.split(",")
```

turns:

```text
"1,2,#,#,#"
```

into:

```python
["1", "2", "#", "#", "#"]
```

### Complexity

```text
time: O(n)
space: O(n)
```

---

# Tree Recursion Patterns Summary

## 1. Return-only recursion

Use when the answer at root depends directly on child answers.

Examples:

```text
Maximum Depth
Same Tree
Invert Tree
```

## 2. Return one thing, update another

Use when the best answer might appear inside a subtree and the parent needs different information.

Examples:

```text
Diameter
Maximum Path Sum
Balanced Tree
```

Pattern:

```text
return value = what parent needs
global update = best answer/check at this node
```

## 3. Carry state downward

Use when each node needs information from the path above it.

Examples:

```text
Good Nodes
Validate BST
```

Pattern:

```python
dfs(node, state_from_parent)
```

## 4. Search for some node

Use when the condition only needs to be true somewhere.

Examples:

```text
Subtree of Another Tree
Lowest Common Ancestor
```

Pattern:

```python
if current node works:
    return True

return search(left) or search(right)
```

## 5. Build tree with boundaries

Use when traversal arrays define recursive subproblems.

Examples:

```text
Construct Tree from Preorder/Inorder
```

Pattern:

```text
preorder chooses root
inorder defines subtree bounds
```

---

# Personal Takeaways

- Write the helper contract before coding.
- If something must be true at every node, check it while visiting every node.
- If something only needs to be true at one node, search current node, then left or right.
- If the answer might not pass through the root, use a global/member variable.
- If a helper returns information to a parent, be careful not to return a value that forks through both children.
- For BSTs, use the invariant. It often allows following one path down the tree.
- For BFS on trees, use `deque` and `popleft()`.
- For preorder/inorder/postorder, the only difference is where the action happens.
