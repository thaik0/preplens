# Trie Notes

## Core idea

A trie stores keys by breaking them into ordered components and sharing common prefixes.

For strings, each level usually represents one character:

```text
root -> c -> a -> t
```

The root is a sentinel node. It does not represent a real character.

```python
class TrieNode:
    def __init__(self):
        self.children = {}   # character -> TrieNode
        self.is_word = False
```

A path existing does not mean a complete word exists. If `"apple"` is inserted, the path for `"app"` exists, but `"app"` is only a word if its final node has `is_word = True`.

A hashmap gives average `O(1)` child lookup. A normal `dict` is usually safer than `defaultdict`, since missing lookups during search should not create nodes.

---

# 208. Implement Trie

Use iterative traversal for insert, exact search, and prefix search. This uses `O(1)` auxiliary call-stack space.

```python
class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root

        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]

        node.is_word = True

    def search(self, word: str) -> bool:
        node = self.root

        for char in word:
            if char not in node.children:
                return False
            node = node.children[char]

        return node.is_word

    def startsWith(self, prefix: str) -> bool:
        node = self.root

        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]

        return True
```

For a key of length `L`:

```text
insert:     O(L)
search:     O(L)
startsWith: O(L)
space:      O(total trie nodes created)
```

Key takeaway:

```text
A path means a prefix exists.
is_word means a complete word ends there.
```

---

# 211. Design Add and Search Words

This is a trie plus wildcard DFS.

A normal character follows one edge. A `"."` can match any child, so the search branches.

```python
def search(self, word: str) -> bool:
    def dfs(i, node):
        if i == len(word):
            return node.is_word

        char = word[i]

        if char == ".":
            for child in node.children.values():
                if dfs(i + 1, child):
                    return True
            return False

        if char not in node.children:
            return False

        return dfs(i + 1, node.children[char])

    return dfs(0, self.root)
```

Why `i == len(word)`?

`i` is the next character to process. Once `i` reaches the word length, every character has been consumed.

```text
dfs(0, root) -> process first character
...
dfs(len(word), node) -> nothing left to process
```

Complexity:

```text
No wildcard: O(L)
With wildcards: O(number of trie nodes explored)
```

The key optimization is short-circuiting:

```python
if dfs(...):
    return True
```

---

# 212. Word Search II

Use:

```text
Trie + grid DFS/backtracking
```

The trie stores all candidate words. DFS explores board paths while following valid trie prefixes.

This avoids searching the board separately for every word and shares work across common prefixes.

## Correct DFS order

For `dfs(r, c, parent)`:

```text
1. Read board[r][c]
2. Check whether it exists in parent.children
3. Move to that trie child
4. Record a word if one ends there
5. Mark the cell visited
6. Explore all four neighbors
7. Restore the cell
```

```python
def dfs(r, c, parent):
    char = board[r][c]

    if char not in parent.children:
        return

    node = parent.children[char]

    if node.word:
        result.append(node.word)
        node.word = None

    board[r][c] = "#"

    for dr, dc in directions:
        nr, nc = r + dr, c + dc

        if (
            0 <= nr < rows
            and 0 <= nc < cols
            and board[nr][nc] != "#"
        ):
            dfs(nr, nc, node)

    board[r][c] = char

    if not node.children and node.word is None:
        del parent.children[char]
```

## Why the trie can feel one step behind

The root does not represent a character.

When you call:

```python
dfs(r, c, root)
```

that call consumes `board[r][c]` and moves from the root into the matching child.

When recursing to a neighbor, pass the current node:

```python
dfs(nr, nc, node)
```

Do not move into the neighbor's trie child before calling DFS, or that character will be consumed twice.

## Avoid revisiting cells

Use standard backtracking:

```text
save character
mark visited
explore
restore character
```

```python
char = board[r][c]
board[r][c] = "#"
...
board[r][c] = char
```

## Optimization 1: remove found words

```python
if node.word:
    result.append(node.word)
    node.word = None
```

This prevents duplicate results, so a set is unnecessary.

## Optimization 2: prune dead branches

```python
if not node.children and node.word is None:
    del parent.children[char]
```

If no word and no child remain below a prefix, future searches should not enter it.

## Complexity

Trie construction:

```text
O(total characters across all words)
```

The board search can still be exponential in maximum word length in the worst case because the DFS branches. The trie and pruning improve practical runtime by cutting off paths that are not valid prefixes.

---

# General trie patterns

Consider a trie for:

- prefix lookup
- autocomplete
- wildcard dictionary search
- searching many words against one board
- lexicographic traversal
- shared prefixes
- binary XOR problems using bit tries

A trie can store any ordered sequence of tokens, not only characters:

```text
characters
bits
digits
file-path components
words in phrases
URL segments
```

Broader definition:

```text
A trie stores keys by sharing common prefixes.
```

---

# Common mistakes

## Storing entire words in each node

Standard tries usually store one token per level:

```text
root -> a -> p -> p -> l -> e
```

## Forgetting the word-end marker

A prefix path is not automatically a complete word.

## Advancing the trie twice

In board DFS:

```python
node = parent.children[char]
```

already consumes the current cell.

Pass `node` to neighbor calls.

## Returning after the first neighbor

Word Search II must explore every valid branch. Do not `return dfs(...)` inside the neighbor loop.

## Forgetting to restore visited state

Backtracking requires:

```text
mark -> explore -> restore
```

## Using `defaultdict` carelessly

A missing lookup during search may accidentally mutate the trie.

---

# Interview summary

> A trie stores one token per level and shares common prefixes. Each node maps the next token to a child and marks whether a complete key ends there. Simple insert and lookup are iterative and linear in key length. When wildcards or grid paths introduce branching, I use DFS/backtracking. For Word Search II, I also remove found words and prune exhausted branches to reduce repeated work.
