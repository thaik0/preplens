# Sliding Window — Problem Solving Notes

## Core Idea

Sliding window problems are about maintaining information about a contiguous region of an array or string while moving through it efficiently.

Instead of recomputing the answer from scratch for every possible substring/subarray, keep a window:

```text
s[l:r+1]
```

and update your state as:
- `r` expands the window
- `l` shrinks the window

Mental rule:

```text
Expand right to include new information.
Shrink left when the window violates the condition or when trying to minimize.
```

---

# Main Sliding Window Patterns

## 1. Variable-Size Window

Use when the window can grow and shrink dynamically.

Common for:
- Longest Substring Without Repeating Characters
- Longest Repeating Character Replacement
- Minimum Window Substring

General shape:

```python
l = 0

for r in range(len(s)):
    # add s[r] to the window

    while window_is_invalid:
        # remove s[l] from the window
        l += 1

    # update answer
```

Mental question:

```text
What condition makes the current window invalid?
```

---

## 2. Fixed-Size Window

Use when the target window length is known.

Common for:
- Permutation in String
- Sliding Window Maximum

General shape:

```python
l = 0

for r in range(len(s)):
    # add s[r]

    if r - l + 1 == k:
        # check/process window
        # remove s[l]
        l += 1
```

Mental rule:

```text
For fixed-size windows:
add right -> when size is k, check -> remove left.
```

---

## 3. Expand Until Valid, Then Shrink

Use when looking for the minimum valid window.

Common for:
- Minimum Window Substring

General shape:

```python
for r in range(len(s)):
    # add s[r]

    while window_is_valid:
        # record answer
        # remove s[l]
        l += 1
```

Mental rule:

```text
For minimum windows:
expand until valid, then shrink as much as possible.
```

---

## 4. Monotonic Deque Window

Use when you need the max/min over every sliding window.

Common for:
- Sliding Window Maximum

The deque stores candidate indices, not values.

For maximum:

```text
deque values are decreasing from front to back
front is the max of the current window
```

Mental rule:

```text
Values tell you order.
Indices tell you expiration.
Sliding window max needs both, so store indices.
```

---

# General Things Learned

## 1. Use window length from indices

Instead of relying on set length or count length, use:

```python
r - l + 1
```

This directly represents the current window size.

---

## 2. Every shrink must update the window state

If moving `l`, remove the old left character first:

```python
count[s[l]] -= 1
l += 1
```

Mental rule:

```text
Pointer movement and state updates must stay synchronized.
```

---

## 3. Fixed-size windows should check before shrinking

For fixed-size sliding windows:

```text
add right -> if size == target, check answer -> remove left
```

A common bug is removing left before checking, which means you never evaluate the full window.

---

## 4. Some windows must be exactly valid; others can have surplus

Permutation in String:

```text
window counts must exactly equal target counts
```

Minimum Window Substring:

```text
window counts only need to cover target counts
surplus characters are allowed
```

This distinction matters a lot.

---

## 5. A stale value can sometimes be okay

In Longest Repeating Character Replacement, `max_freq` can be stale.

It represents:

```text
the highest frequency of any character we have seen while expanding windows
```

Even if it is not exact for the current window, it will not create a fake answer larger than the true optimum.

Mental rule:

```text
max_freq may delay shrinking, but it does not make us miss the optimal length.
```

---

# Problem-by-Problem Breakdown

## 121. Best Time to Buy and Sell Stock

Core pattern:

```text
one-pass sliding minimum
```

Overarching idea:
- Track the lowest price seen so far.
- At each day, pretend you sell today.
- Profit is `price - min_price`.
- Update best profit.

Code shape:

```python
min_price = float("inf")
best = 0

for price in prices:
    min_price = min(min_price, price)
    best = max(best, price - min_price)

return best
```

Mental note:

```text
Buy must happen before sell.
So as you scan left to right, keep the best buy price seen so far.
```

Complexity:
- Time: `O(n)`
- Extra space: `O(1)`

---

## 3. Longest Substring Without Repeating Characters

Core pattern:

```text
variable-size window with a set
```

Overarching idea:
- Maintain a window with no duplicate characters.
- If `s[r]` is already in the set, shrink from the left until it is gone.
- Then add `s[r]`.

Clean pattern:

```python
used = set()
l = 0
best = 0

for r in range(len(s)):
    while s[r] in used:
        used.remove(s[l])
        l += 1

    used.add(s[r])
    best = max(best, r - l + 1)

return best
```

Important invariant:

```text
used contains exactly the characters in s[l:r+1], with no duplicates.
```

Mental note:

```text
Cleaner pattern is:
while s[r] in used, remove from the left.
Then add s[r].
```

Complexity:
- Time: `O(n)`
- Extra space: `O(min(n, alphabet size))`

---

## 424. Longest Repeating Character Replacement

Core pattern:

```text
variable-size window + max frequency
```

Overarching idea:
- For any window, the best target character is the most frequent character in that window.
- Every other character would need to be replaced.

For a window:

```text
replacements_needed = window_length - max_freq
```

The window is valid if:

```text
window_length - max_freq <= k
```

Code shape:

```python
from collections import defaultdict

freq = defaultdict(int)
l = 0
max_freq = 0
best = 0

for r in range(len(s)):
    freq[s[r]] += 1
    max_freq = max(max_freq, freq[s[r]])

    while (r - l + 1) - max_freq > k:
        freq[s[l]] -= 1
        l += 1

    best = max(best, r - l + 1)

return best
```

Why stale `max_freq` is okay:

```text
max_freq records a strongest repeated-character count we have seen.
It may be slightly stale after shrinking, but it only delays shrinking.
It will not create an answer larger than the true solution.
```

Mental note:

```text
Instead of trying every target letter, let the window's most frequent letter be the target.
```

Complexity:
- Time: `O(n)`
- Extra space: `O(1)` for uppercase English letters

---

## 567. Permutation in String

Core pattern:

```text
fixed-size anagram window
```

Overarching idea:
- A permutation of `s1` appears in `s2` if some window of length `len(s1)` has the same character counts as `s1`.
- Use 26-length arrays for lowercase letters.

Simple standard version:

```python
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        if len(s1) > len(s2):
            return False

        target = [0] * 26
        window = [0] * 26

        for c in s1:
            target[ord(c) - ord('a')] += 1

        l = 0

        for r in range(len(s2)):
            window[ord(s2[r]) - ord('a')] += 1

            if r - l + 1 == len(s1):
                if window == target:
                    return True

                window[ord(s2[l]) - ord('a')] -= 1
                l += 1

        return False
```

Important detail:

```text
Compare before removing left.
Otherwise you never check the full-size window.
```

Array comparison cost:

```text
window == target is O(26), which is O(1)
```

So total time is:

```text
O(26 * len(s2)) = O(len(s2))
```

### Matches optimization

Instead of comparing all 26 buckets each time, maintain:

```text
matches = number of character-count buckets that currently match
```

Then the window is a permutation when:

```text
matches == 26
```

When one character enters or leaves, only that one bucket changes, so you update `matches` based on whether the bucket became equal or stopped being equal.

Mental note:

```text
Comparing arrays each step is already standard.
The matches version is only a constant-factor optimization.
```

Complexity:
- Time: `O(len(s2))`
- Extra space: `O(1)`

---

## 76. Minimum Window Substring

Core pattern:

```text
expand until valid, then shrink while valid
```

Overarching idea:
- `t` is the requirement.
- `s` is the search space.
- Window can contain extra characters.
- You need the smallest substring of `s` that covers all counts in `t`.

Key variable roles:

```text
need = counts of t
window = counts of current s[l:r+1]
have = number of required character types currently satisfied
need_types = number of distinct required character types
```

A character type is satisfied when:

```python
window[c] == need[c]
```

The window is valid when:

```python
have == need_types
```

Code shape:

```python
from collections import Counter, defaultdict

class Solution:
    def minWindow(self, s: str, t: str) -> str:
        if len(t) > len(s):
            return ""

        need = Counter(t)
        window = defaultdict(int)

        have = 0
        need_types = len(need)

        best_len = float("inf")
        best_l = 0
        best_r = 0

        l = 0

        for r in range(len(s)):
            c = s[r]
            window[c] += 1

            if c in need and window[c] == need[c]:
                have += 1

            while have == need_types:
                if r - l + 1 < best_len:
                    best_len = r - l + 1
                    best_l = l
                    best_r = r

                left_char = s[l]
                window[left_char] -= 1

                if left_char in need and window[left_char] < need[left_char]:
                    have -= 1

                l += 1

        if best_len == float("inf"):
            return ""

        return s[best_l:best_r + 1]
```

Important:
- Unlike Permutation in String, the window does **not** need exact equality.
- Surplus characters are allowed.
- The answer should usually be sliced at the end using saved indices.

Mental note:

```text
t = requirement.
s = search space.
Expand r until valid.
While valid, record answer and shrink l.
```

Complexity:
- Time: `O(len(s) + len(t))`
- Extra space: `O(len(t))` or `O(alphabet size)`

---

## 239. Sliding Window Maximum

Core pattern:

```text
monotonic decreasing deque of indices
```

Overarching idea:
- Need the maximum value in every window of size `k`.
- A normal deque can store candidates for max.
- Keep values decreasing from front to back.
- Store indices so you know when elements expire from the window.

Invariant:

```text
q stores indices.
nums[q[0]] is the max of the current window.
values nums[q[0]], nums[q[1]], ... are decreasing.
all indices in q are inside the current or upcoming window.
```

Code shape:

```python
from collections import deque

class Solution:
    def maxSlidingWindow(self, nums: list[int], k: int) -> list[int]:
        q = deque()
        res = []

        for r in range(len(nums)):
            while q and nums[r] > nums[q[-1]]:
                q.pop()

            q.append(r)

            if q[0] <= r - k:
                q.popleft()

            if r >= k - 1:
                res.append(nums[q[0]])

        return res
```

Why indices instead of values?

```text
Values tell you ordering.
Indices tell you expiration.
Sliding window max needs both.
```

Duplicates:
- Using `>` keeps equal values in the deque.
- This is safe because if the older duplicate expires, the newer duplicate is still available.

Mental note:

```text
Use a deque storing decreasing numbers by their indices.
Each index is pushed once and popped at most once, so runtime is O(n).
```

Complexity:
- Time: `O(n)`
- Extra space: `O(k)`

---

# Quick Pattern Table

| Problem | Pattern | Key Idea |
|---|---|---|
| 121. Best Time to Buy/Sell Stock | One-pass min | Track lowest buy price so far |
| 3. Longest Substring Without Repeats | Set window | Shrink while duplicate exists |
| 424. Longest Repeating Character Replacement | Max frequency window | Valid if window_len - max_freq <= k |
| 567. Permutation in String | Fixed-size count window | Compare 26-count arrays |
| 76. Minimum Window Substring | Expand valid, shrink minimum | Use have/need, surplus allowed |
| 239. Sliding Window Maximum | Monotonic deque | Decreasing indices, front is max |

---

# Sliding Window Checklist

Before coding, ask:

```text
1. Is the window fixed-size or variable-size?
2. What does l represent?
3. What does r represent?
4. What state do I update when r expands?
5. What condition makes the window invalid?
6. What state do I update when l shrinks?
7. Do I update the answer before or after shrinking?
8. Is this an exact-count problem or a coverage problem?
9. Can the window have surplus characters?
10. Do I need a monotonic deque for max/min?
```

Core trigger summary:

```text
Longest valid substring -> expand right, shrink while invalid
Fixed-size anagram -> count arrays over length k
Minimum covering substring -> expand until valid, shrink while valid
Window max/min -> monotonic deque of indices
Stock profit -> track best previous buy price
```

---

# Common Bugs

## Bug 1: Checking after shrinking fixed-size window

Wrong:

```python
if window_size == k:
    remove_left()
    check_answer()
```

Right:

```python
if window_size == k:
    check_answer()
    remove_left()
```

---

## Bug 2: Treating minimum window as exact equality

For Minimum Window Substring, this is wrong:

```text
window counts == target counts
```

because the valid window can have extra characters.

Correct:

```text
window counts cover target counts
```

---

## Bug 3: Forgetting to update state when moving `l`

Whenever you do:

```python
l += 1
```

you usually need to remove the old `s[l]` from the window state first.

---

## Bug 4: Trying to heap Sliding Window Maximum

A heap can work with lazy deletion, but it is more annoying with expired elements and duplicates.

Cleaner:

```text
monotonic deque storing indices
```

---

## Bug 5: Overthinking O(26)

For lowercase/uppercase alphabet count arrays:

```text
O(26) = O(1)
```

So comparing arrays of length 26 is usually acceptable.
