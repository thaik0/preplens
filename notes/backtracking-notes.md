# Backtracking — Problem Solving Notes

## Core Idea

Backtracking is controlled brute force.

You are exploring a decision tree, but you keep the current partial solution in a shared state and undo changes after exploring a branch.

Core pattern:

```text
choose -> recurse -> undo
```

In code:

```python
cur.append(choice)
backtrack(next_state)
cur.pop()
```

Mental rule:

```text
If you mutate shared state, undo it.
If you pass a new copied state, no undo is needed.
```

Backtracking usually asks:

```text
What choices can I make from here?
What state do I need to carry?
When is the current path complete?
How do I undo the choice?
How do I avoid duplicate branches?
```

---

## Main Templates

## 1. Include / Exclude Template

Use this when each element has a binary choice:

```text
take it or skip it
```

Common for:
- Subsets
- Some versions of Combination Sum

Shape:

```python
def backtrack(i):
    if i == len(nums):
        res.append(cur.copy())
        return

    # skip nums[i]
    backtrack(i + 1)

    # include nums[i]
    cur.append(nums[i])
    backtrack(i + 1)
    cur.pop()
```

Mental model:

```text
At index i, decide whether nums[i] belongs in the current result.
```

---

## 2. For-Loop Choices Template

Use this when you are choosing the next item from several possible options.

Common for:
- Combination Sum II
- Subsets II
- Palindrome Partitioning
- Letter Combinations
- Many combination-style problems

Shape:

```python
def backtrack(start):
    for j in range(start, len(nums)):
        cur.append(nums[j])
        backtrack(j + 1)
        cur.pop()
```

Mental model:

```text
From this position, choose the next piece.
```

Key distinction:

```text
Include/exclude = binary decision at one index.
For-loop = choose one next option among many.
```

---

## 3. Permutation Template

Use this when order matters and each position can choose any unused element.

Common for:
- Permutations
- Arrangement problems
- Ordering problems

Shape:

```python
used = [False] * len(nums)

def backtrack():
    if len(cur) == len(nums):
        res.append(cur.copy())
        return

    for i in range(len(nums)):
        if used[i]:
            continue

        cur.append(nums[i])
        used[i] = True

        backtrack()

        cur.pop()
        used[i] = False
```

Mental rule:

```text
Combinations/subsets: move forward with start index.
Permutations: each slot can use any unused number.
```

Before coding, ask:

```text
Does order matter?
- No -> use start index and move forward.
- Yes -> choose any unused element.
```

---

## 4. Grid Backtracking Template

Use this when you explore a grid path where cells are only visited for the current path.

Common for:
- Word Search
- Maze/path search
- Island-style DFS with temporary visited state

Shape:

```python
def dfs(r, c, i):
    if invalid:
        return False

    if goal:
        return True

    mark cell as used

    for each direction:
        if dfs(next_r, next_c, i + 1):
            unmark cell
            return True

    unmark cell
    return False
```

Mental distinction:

```text
Normal DFS:
visited often stays visited forever.

Backtracking grid DFS:
visited only applies to the current path.
After the path is explored, undo it.
```

---

## 5. Constraint Set Template

Use this when checking whether a choice is legal would be expensive if you scanned the whole board/state.

Common for:
- N-Queens
- Sudoku
- Constraint satisfaction problems

Shape:

```python
if choice violates constraints:
    continue

place choice
add constraints

backtrack(next_state)

remove constraints
undo choice
```

Mental rule:

```text
Do not track the whole world.
Track the minimum constraints needed to decide whether the next choice is legal.
```

For N-Queens:

```text
board = output state
sets = validity state
```

---

## General Things Learned

## 1. `cur.copy()` matters

When saving the current path, use:

```python
res.append(cur.copy())
```

not:

```python
res.append(cur)
```

because `cur` is a mutable list that keeps changing later.

Mental rule:

```text
When saving a mutable path/list into results, save a copy.
```

---

## 2. Backtracking state can be explicit or shared

Two common styles:

### Shared mutable state

```python
cur.append(x)
backtrack(...)
cur.pop()
```

This is memory-efficient but requires undo.

### New copied state

```python
backtrack(cur + [x])
```

This is simpler sometimes, but creates more lists.

Mental rule:

```text
Mutate shared state -> undo.
Create new state -> no undo needed.
```

---

## 3. Duplicate skipping happens at the same recursion depth

For duplicate-safe subset/combination problems:

```python
if j > start and nums[j] == nums[j - 1]:
    continue
```

Read this as:

```text
At the same decision level, do not start the same branch twice.
```

This does not mean "never use duplicate values."

Example:

```text
nums = [1, 2, 2]
```

At the same level, skip the second `2` as a starting choice.

But after choosing the first `2`, choosing the second `2` deeper is allowed, which creates:

```text
[2, 2]
```

Mental rule:

```text
Same-depth duplicate = skip.
Deeper duplicate after choosing one = allowed.
```

---

## 4. The loop often already represents the "continue" choice

In problems like Palindrome Partitioning, the loop tries every stopping point.

```python
for i in range(start, len(s)):
    piece = s[start:i + 1]
```

So do not add an extra "single character branch" and "long substring branch."

Mental rule:

```text
The loop chooses where to cut.
The validity check decides whether that cut is allowed.
```

---

## 5. Return values matter in search problems

When a recursive call returns a boolean, use it.

Wrong idea:

```python
dfs(next_state)
```

Better:

```python
if dfs(next_state):
    return True
```

For path search:

```text
One neighbor succeeding means success.
One neighbor failing does not mean failure.
Only fail after all neighbors fail.
```

---

## 6. Cleanup must happen before returning after mutation

If you mutate the board/path/state, restore it before returning.

Example:

```python
board[r][c] = "*"

if dfs(...):
    board[r][c] = temp
    return True

board[r][c] = temp
return False
```

Mental rule:

```text
Backtracking cleanup must happen before every return after mutation.
```

---

## 7. Avoid template interference

Many backtracking problems look similar, but the middle line changes.

Quick distinction:

```text
Subsets:
include/exclude or choose forward

Combination Sum:
can reuse -> recurse with same index

Combination Sum II:
no reuse -> recurse with next index

Permutations:
order matters -> choose any unused number

Subsets II:
duplicates -> sort and skip same-depth duplicates

Palindrome Partitioning:
choose next substring/cut

Word Search:
DFS path with temporary visited cells

N-Queens:
place one queen per row using constraint sets
```

---

# Problem-by-Problem Breakdown

## Subsets

Core pattern:

```text
include / exclude
```

Overarching idea:
- Each number can either be included or excluded.
- There are `2^n` subsets.
- Save a copy when a subset is complete.

Mental model:

```text
At index i, decide whether nums[i] is in the subset.
```

Possible structure:

```python
def backtrack(i):
    if i == len(nums):
        res.append(cur.copy())
        return

    backtrack(i + 1)

    cur.append(nums[i])
    backtrack(i + 1)
    cur.pop()
```

Alternative for-loop style is also valid:

```python
def backtrack(start):
    res.append(cur.copy())

    for j in range(start, len(nums)):
        cur.append(nums[j])
        backtrack(j + 1)
        cur.pop()
```

Mental note:

```text
Subsets = every element is optional.
```

---

## Combination Sum

Core pattern:

```text
include/reuse or skip
```

Overarching idea:
- You need combinations that sum to target.
- Each candidate can be reused unlimited times.
- If you include candidates[i], you stay at `i`.
- If you skip it, you move to `i + 1`.

Mental model:

```text
Use it again or move past it.
```

Important recursion:

```python
# include current candidate
cur.append(candidates[i])
backtrack(i, total + candidates[i])
cur.pop()

# skip current candidate
backtrack(i + 1, total)
```

Optimized for-loop style:
- Sort candidates.
- Try choices from `start`.
- Recurse with `i`, not `i + 1`, because reuse is allowed.
- Break when `total + candidates[i] > target`.

Mental note:

```text
Reuse allowed -> recurse with same index.
```

---

## Combination Sum II

Core pattern:

```text
sorted for-loop choices + no reuse + skip duplicates
```

Overarching idea:
- Each candidate can be used at most once.
- Candidates may contain duplicates.
- Sort first so duplicates are adjacent.
- Recurse with `j + 1` because no reuse.

Key duplicate skip:

```python
if j > start and candidates[j] == candidates[j - 1]:
    continue
```

Pruning:

```python
if total + candidates[j] > target:
    break
```

Mental model:

```text
Choose the next number from remaining candidates.
Do not start the same branch twice at the same depth.
```

Mental note:

```text
Combination Sum II:
sort
for-loop from start
skip same-depth duplicates
recurse with j + 1
```

---

## Permutations

Core pattern:

```text
choose any unused number
```

Overarching idea:
- Order matters.
- There is no `start` index.
- Each position can use any number that has not already been used.

Mental model:

```text
I am filling slots.
For each slot, choose any unused number.
```

Common state:
- `cur`
- `used`

Use either:

```python
used = set()
```

or:

```python
used = [False] * len(nums)
```

Both are `O(1)` lookup on average, but a boolean list is usually faster in practice because it avoids hashing.

Mental note:

```text
Permutations -> loop over all nums every time.
Combinations -> loop from start.
```

---

## Subsets II

Core pattern:

```text
Subsets + sorting + skip duplicates
```

Overarching idea:
- Generate all unique subsets.
- Sort so duplicates are adjacent.
- Use the for-loop template.
- Skip duplicate choices at the same recursion depth.

Key line:

```python
if j > start and nums[j] == nums[j - 1]:
    continue
```

Why this does not skip all duplicates:
- It only skips duplicates at the same level.
- If you already chose one duplicate, choosing the next duplicate deeper is allowed.

Mental note:

```text
Subsets II is output-bound.
The important optimization is avoiding duplicate branches.
```

Complexity:
- Worst-case output size is `2^n`.
- Copying subsets can make total output cost `O(n * 2^n)`.

---

## Letter Combinations of a Phone Number

Core pattern:

```text
variable-depth nested loops
```

Overarching idea:
- Each digit maps to several letters.
- At each digit, choose one possible letter.
- Recursion replaces writing an unknown number of nested loops.

Mental model:

```text
backtrack(i) = the loop for digit i
```

State:
- index `i`
- current character list

Choices:
- each character in `mapping[digits[i]]`

Base case:
- `i == len(digits)`

Important edge case:

```python
if not digits:
    return []
```

Mental note:

```text
Letter Combinations = choose one letter per digit.
```

---

## Word Search

Core pattern:

```text
grid DFS + backtracking
```

Overarching idea:
- Need to determine whether a word exists as a path in the board.
- Each cell can be used at most once in the current path.
- Visited state is temporary.
- After exploring a path, undo the visited mark.

State:

```text
(r, c, i)
```

Meaning:

```text
Can I match word[i] at board[r][c]?
```

Common optimizations:
- Count letters first. If board lacks enough of any character, return `False`.
- If the last character is rarer than the first, reverse the word.
- Mark the board in-place instead of using a visited set.
- Only start DFS from cells matching `word[0]`.

In-place marking idea:

```python
temp = board[r][c]
board[r][c] = "*"

# explore

board[r][c] = temp
```

Important search rule:

```text
One neighbor succeeding means success.
One neighbor failing does not mean failure.
Only fail after all neighbors fail.
```

Mental note:

```text
Word Search = DFS where visited applies only to the current path.
```

---

## Palindrome Partitioning

Core pattern:

```text
choose next substring/cut
```

Overarching idea:
- Partition the string into substrings.
- Every chosen substring must be a palindrome.
- At each start index, try every possible ending index.

State:

```text
start index
```

Choice:

```python
piece = s[start:i + 1]
```

Only recurse if:

```python
is_palindrome(piece)
```

Base case:

```python
if start == len(s):
    res.append(cur.copy())
```

Mental model:

```text
The loop chooses where to cut.
The palindrome check decides whether the cut is valid.
```

Important:
- Single-character substrings are already handled by the first loop iteration.
- Do not create a separate single-character branch.

Mental note:

```text
Palindrome Partitioning = choose the next palindrome chunk, then recurse on the suffix.
```

---

## Generate Parentheses

Core pattern:

```text
build a valid string under constraints
```

Overarching idea:
- You are building a length `2n` string.
- You can add `"("` if you still have left parentheses remaining.
- You can add `")"` only if it would not make the string invalid.

Using remaining counts:
- `ls` = left parentheses remaining
- `rs` = right parentheses remaining

Rules:

```python
if ls > 0:
    add "("

if rs > ls:
    add ")"
```

Why `rs > ls`?

```text
It means you have placed more "(" than ")" so far, so it is legal to close one.
```

Mental note:

```text
Remaining-count version:
Can add "(" if left remaining > 0.
Can add ")" if right remaining > left remaining.
```

---

## N-Queens

Core pattern:

```text
place one queen per row using constraint sets
```

Overarching idea:
- Place one queen in each row.
- Try each column.
- Skip positions that conflict with earlier queens.
- Use sets to check conflicts in `O(1)`.

Track constraints:

```python
cols = set()
pos_diag = set()  # r + c
neg_diag = set()  # r - c
```

Conflict check:

```python
if c in cols or (r + c) in pos_diag or (r - c) in neg_diag:
    continue
```

Diagonal rules:

```text
same r - c -> same \ diagonal
same r + c -> same / diagonal
```

Why sets are better than marking attacked squares:
- Multiple queens can attack the same empty square.
- If you mark attacked squares with `X`, undoing one queen may erase an attack from another queen.
- Sets do not track attacked squares.
- Sets track queen-occupied columns and diagonals.
- In a valid partial board, no two queens share the same column or diagonal, so undoing is exact.

Mental rule:

```text
Do not track every attacked square.
Track the constraints that make a new queen illegal.
```

N-Queens state separation:

```text
board = output state
cols/diags = validity state
```

---

# Quick Pattern Table

| Problem Type | Pattern | Key Question |
|---|---|---|
| Each item optional | Include / exclude | Take it or skip it? |
| Choose next element from remaining | For-loop choices | What can I choose next? |
| Reuse allowed | Recurse with same index | Can I use this again? |
| Reuse not allowed | Recurse with next index | Move past this choice? |
| Duplicates | Sort + skip same-depth duplicates | Am I starting the same branch twice? |
| Order matters | Choose any unused | Which unused item fills this slot? |
| String partition | Choose next cut | Is this piece valid? |
| Grid path | DFS + temporary visited | Can this path continue? |
| Constraint board | Sets for constraints | Is this placement legal? |

---

# Backtracking Checklist

Before coding, ask:

```text
1. What is the partial solution?
2. What choices do I have from here?
3. What state changes when I choose something?
4. What is the base case?
5. When do I append to the result?
6. Do I need cur.copy()?
7. Do I mutate shared state?
8. If yes, where do I undo it?
9. Are duplicates possible?
10. If duplicates exist, should I sort and skip same-depth duplicates?
11. Does order matter?
12. Am I choosing from remaining forward items or any unused item?
13. Is there a pruning condition?
```

Core trigger summary:

```text
Subsets -> include/exclude or choose-forward
Combination Sum -> reuse means same index
Combination Sum II -> no reuse, skip duplicates
Permutations -> any unused number
Subsets II -> same-depth duplicate skip
Letter Combinations -> variable nested loops
Word Search -> grid DFS with temporary visited
Palindrome Partitioning -> choose next valid substring
Generate Parentheses -> build under open/close constraints
N-Queens -> one row at a time + constraint sets
```
