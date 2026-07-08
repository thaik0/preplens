# Binary Search — Problem Solving Notes

## Core Idea

Binary search is about using a sorted or monotonic structure to eliminate half of the search space each step.

The most important question is:

```text
What exactly am I searching for?
```

Common answers:
- an exact target
- the first value/index that works
- the last value/index that works
- the minimum feasible answer
- the maximum feasible answer
- the correct partition

Mental rule:

```text
Binary search is not just about sorted arrays.
It is about monotonic decisions.
```

---

# The Three Main Binary Search Styles

## 1. Exact Target Search

Use when asking:

```text
Is this exact target in the array?
```

Template:

```python
l, r = 0, len(nums) - 1

while l <= r:
    mid = (l + r) // 2

    if nums[mid] == target:
        return mid
    elif nums[mid] < target:
        l = mid + 1
    else:
        r = mid - 1

return -1
```

Invariant:

```text
If the target exists, it is inside nums[l:r+1].
```

Key rule:

```text
mid has been checked.
If mid is wrong, move past it.
```

So:
- too small -> `l = mid + 1`
- too large -> `r = mid - 1`

Mental note:

```text
Exact search:
while l <= r
move both sides past mid when mid is wrong
```

---

## 2. First True / Lower Bound

Use when the condition looks like:

```text
False False False True True True
```

You want the first `True`.

Template:

```python
l, r = low, high

while l < r:
    mid = (l + r) // 2

    if works(mid):
        r = mid
    else:
        l = mid + 1

return l
```

Key rule:

```text
If mid works, keep it because it might be the first valid answer.
If mid fails, remove it.
```

So:
- works -> `r = mid`
- fails -> `l = mid + 1`

Examples:
- first index where `nums[i] >= target`
- minimum speed that works
- minimum capacity that works
- first bad version
- search insert position

Mental note:

```text
First true:
mid rounds down
works -> r = mid
fails -> l = mid + 1
```

---

## 3. Last True

Use when the condition looks like:

```text
True True True False False False
```

You want the last `True`.

Template:

```python
l, r = low, high

while l < r:
    mid = (l + r + 1) // 2

    if works(mid):
        l = mid
    else:
        r = mid - 1

return l
```

Key rule:

```text
If mid works, keep it because it might be the last valid answer.
If mid fails, remove it.
```

So:
- works -> `l = mid`
- fails -> `r = mid - 1`

Why round up?

```text
If l + 1 == r and mid rounds down, mid == l.
Then l = mid makes no progress.
```

Mental note:

```text
Last true:
round mid upward
works -> l = mid
fails -> r = mid - 1
```

---

# Anti-Infinite-Loop Rules

When using:

```python
while l < r:
```

you must guarantee that every branch shrinks the interval.

## Dangerous combination 1

```python
mid = (l + r) // 2
l = mid
```

This can infinite loop.

Example:

```text
l = 0, r = 1
mid = 0
l = mid = 0
```

No progress.

Fix:

```python
mid = (l + r + 1) // 2
l = mid
```

---

## Dangerous combination 2

```python
mid = (l + r + 1) // 2
r = mid
```

This can infinite loop.

Example:

```text
l = 0, r = 1
mid = 1
r = mid = 1
```

No progress.

Fix:

```python
mid = (l + r) // 2
r = mid
```

---

## Core anti-loop rule

```text
With while l < r:
never round down mid with l = mid
never round up mid with r = mid
```

Another way to remember:

```text
If you keep mid on the left side with l = mid, round mid up.
If you keep mid on the right side with r = mid, round mid down.
```

---

# Problem-by-Problem Breakdown

## 704. Binary Search

Core pattern:

```text
exact target search
```

Overarching idea:
- Standard binary search on a sorted array.
- Return index if found.
- Return `-1` if not found.

Template:

```python
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        l, r = 0, len(nums) - 1

        while l <= r:
            mid = (l + r) // 2

            if nums[mid] == target:
                return mid
            elif nums[mid] < target:
                l = mid + 1
            else:
                r = mid - 1

        return -1
```

Mental note:

```text
Exact target:
while l <= r
if mid is wrong, move past mid
```

Common bug:
- Using `while l < r` without checking the final candidate.

Complexity:
- Time: `O(log n)`
- Space: `O(1)`

---

## 74. Search a 2D Matrix

Core pattern:

```text
binary search row, then binary search inside row
```

Overarching idea:
- Each row is sorted.
- First value of each row is larger than last value of previous row.
- Find the candidate row, then search within it.

One approach:
1. Find the last row whose first value is `<= target`.
2. Binary search inside that row.

Finding the row is a **last true** search.

Condition:

```python
matrix[row][0] <= target
```

Pattern:

```text
True True True False False
```

Code shape:

```python
l, r = 0, len(matrix) - 1

while l < r:
    mid = (l + r + 1) // 2

    if matrix[mid][0] <= target:
        l = mid
    else:
        r = mid - 1

row = matrix[l]
```

Then exact search inside `row`.

Alternative:
- Treat the matrix as a flattened sorted array of length `m * n`.
- Convert index `mid` to row/col:

```python
row = mid // n
col = mid % n
```

Mental note:

```text
Be careful identifying first true vs last true.
For row search:
last row start <= target is last true.
```

Complexity:
- Time: `O(log m + log n)` or `O(log(mn))`
- Space: `O(1)`

---

## 875. Koko Eating Bananas

Core pattern:

```text
first true over answer space
```

Overarching idea:
- Search over possible eating speeds.
- Speeds range from `1` to `max(piles)`.
- For each speed, compute how many hours it takes.
- If the speed works, try smaller.
- If the speed fails, go bigger.

Condition:

```text
Can Koko finish at this speed within h hours?
```

Boolean pattern:

```text
False False False True True True
```

Code:

```python
class Solution:
    def minEatingSpeed(self, piles: list[int], h: int) -> int:
        l, r = 1, max(piles)

        while l < r:
            mid = (l + r) // 2

            time = 0
            for pile in piles:
                time += (pile + mid - 1) // mid

            if time <= h:
                r = mid
            else:
                l = mid + 1

        return l
```

Integer ceiling trick:

```python
(pile + mid - 1) // mid
```

is equivalent to:

```python
math.ceil(pile / mid)
```

for positive integers.

Mental note:

```text
Koko = binary search the minimum speed that works.
If time <= h, speed works, so move left.
If time > h, speed is too slow, so move right.
```

Complexity:
- Time: `O(n log(max(piles)))`
- Space: `O(1)`

---

## 153. Find Minimum in Rotated Sorted Array

Core pattern:

```text
first true / pivot search by comparing to right
```

Overarching idea:
- The minimum is the rotation point.
- Compare `nums[mid]` to `nums[r]`.
- This tells whether the minimum is to the right of `mid` or at/left of `mid`.

Rule:

```text
If nums[mid] > nums[r], the minimum is to the right.
If nums[mid] <= nums[r], the minimum is at mid or to the left.
```

Code:

```python
class Solution:
    def findMin(self, nums: list[int]) -> int:
        l, r = 0, len(nums) - 1

        while l < r:
            mid = (l + r) // 2

            if nums[mid] > nums[r]:
                l = mid + 1
            else:
                r = mid

        return nums[l]
```

Mental note:

```text
Compare to the right side, not the left.
mid > right -> min is right.
mid <= right -> min is at mid or left.
```

Common bug:
- Making conditions where neither branch moves.
- Returning index instead of value.

Complexity:
- Time: `O(log n)`
- Space: `O(1)`

---

## 33. Search in Rotated Sorted Array

Core pattern:

```text
exact search + identify sorted half
```

Overarching idea:
- At every step, at least one half is sorted.
- First identify which half is sorted.
- Then ask whether the target lies inside that sorted half.
- If yes, search that half.
- If no, eliminate that half.

Code:

```python
class Solution:
    def search(self, nums: list[int], target: int) -> int:
        l, r = 0, len(nums) - 1

        while l <= r:
            mid = (l + r) // 2

            if nums[mid] == target:
                return mid

            # left half is sorted
            if nums[l] <= nums[mid]:
                if nums[l] <= target < nums[mid]:
                    r = mid - 1
                else:
                    l = mid + 1

            # right half is sorted
            else:
                if nums[mid] < target <= nums[r]:
                    l = mid + 1
                else:
                    r = mid - 1

        return -1
```

Mental note:

```text
Rotated search:
1. Check which side is sorted.
2. Use sorted side bounds to decide whether target is there.
3. Search there or eliminate that side.
```

If both sides are sorted:
- That just means the current interval is not rotated.
- Choosing the left sorted side first is fine as long as the bounds check is correct.

Complexity:
- Time: `O(log n)`
- Space: `O(1)`

---

## 981. Time Based Key-Value Store

Core pattern:

```text
hashmap + last true binary search
```

Overarching idea:
- Store each key's values as a sorted list of `(timestamp, value)`.
- Since timestamps are inserted in increasing order, just append.
- For `get`, find the last timestamp `<=` query timestamp.

Class/OOP detail:

```text
Use self.var = x to store data inside the object across method calls.
```

Code:

```python
from collections import defaultdict

class TimeMap:

    def __init__(self):
        self.time_map = defaultdict(list)

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.time_map[key].append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        arr = self.time_map[key]

        if not arr:
            return ""

        l, r = 0, len(arr) - 1

        while l < r:
            mid = (l + r + 1) // 2

            if arr[mid][0] <= timestamp:
                l = mid
            else:
                r = mid - 1

        return arr[l][1] if arr[l][0] <= timestamp else ""
```

Mental note:

```text
TimeMap get = last timestamp <= query timestamp.
This is last true.
```

OOP note:

```text
Class = blueprint.
Object = actual instance.
self = the specific object being used.
self.time_map = this object's stored dictionary.
```

Complexity:
- `set`: `O(1)`
- `get`: `O(log n)` for that key
- Space: `O(total set calls)`

---

## 4. Median of Two Sorted Arrays

Core pattern:

```text
binary search over partition count
```

Overarching idea:
- Do not binary search over values.
- Do not binary search both arrays.
- Binary search over how many elements to take from the smaller array into the left half.
- The number taken from the other array is forced.

Let:

```text
from1 = number of elements taken from nums1
from2 = number of elements taken from nums2
```

Then:

```python
from2 = half - from1
```

Boundary values:

```python
left1  = nums1[from1 - 1]
right1 = nums1[from1]

left2  = nums2[from2 - 1]
right2 = nums2[from2]
```

with `-inf` and `inf` for empty sides.

Valid partition condition:

```python
left1 <= right2 and left2 <= right1
```

If valid:
- odd total -> median is `min(right1, right2)`
- even total -> median is `(max(left1, left2) + min(right1, right2)) / 2`

Code:

```python
class Solution:
    def findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float:
        if len(nums2) < len(nums1):
            return self.findMedianSortedArrays(nums2, nums1)

        total = len(nums1) + len(nums2)
        half = total // 2

        l, r = 0, len(nums1)

        while l <= r:
            from1 = (l + r) // 2
            from2 = half - from1

            left1 = float("-inf") if from1 == 0 else nums1[from1 - 1]
            right1 = float("inf") if from1 == len(nums1) else nums1[from1]

            left2 = float("-inf") if from2 == 0 else nums2[from2 - 1]
            right2 = float("inf") if from2 == len(nums2) else nums2[from2]

            if left1 <= right2 and left2 <= right1:
                if total % 2 == 1:
                    return min(right1, right2)

                return (max(left1, left2) + min(right1, right2)) / 2

            elif left2 > right1:
                l = from1 + 1
            else:
                r = from1 - 1
```

Key indexing rule:

```text
from = number of elements taken from array
left value = array[from - 1]
right value = array[from]
```

Movement logic:

```text
left2 > right1:
took too few from nums1, move right

left1 > right2:
took too many from nums1, move left
```

Important bug to avoid:

```text
You are binary searching from1.
So update l/r using from1, not from2.
```

Mental note:

```text
Median of two sorted arrays:
binary search amount taken from smaller array.
Save left1, right1, left2, right2 to make edge cases clean.
```

Complexity:
- Time: `O(log(min(m, n)))`
- Space: `O(1)`

---

# Quick Pattern Table

| Problem | Pattern | Key Idea |
|---|---|---|
| 704. Binary Search | Exact search | `while l <= r`, move past wrong mid |
| 74. Search 2D Matrix | Row search + exact search | Identify first/last true carefully |
| 875. Koko Eating Bananas | First true answer search | Minimum speed that works |
| 153. Find Minimum Rotated Array | Compare mid to right | `mid > right` means min is right |
| 33. Search Rotated Array | Sorted-half exact search | Identify sorted half, then range-check target |
| 981. TimeMap | Last true per key | Last timestamp `<= query` |
| 4. Median Two Sorted Arrays | Partition binary search | Binary search count from smaller array |

---

# Binary Search Checklist

Before coding, ask:

```text
1. Am I searching for an exact target, first true, or last true?
2. What is my search space?
3. What does l represent?
4. What does r represent?
5. Is r inclusive or exclusive?
6. If mid works, do I keep it or remove it?
7. If mid fails, do I keep it or remove it?
8. Can l or r fail to move when l + 1 == r?
9. Is my condition monotonic?
10. Am I returning an index, a value, or a computed answer?
```

---

# Core Trigger Summary

```text
Exact target in sorted array -> closed interval, while l <= r
Minimum valid answer -> first true
Maximum valid answer -> last true
Rotated minimum -> compare mid to right
Rotated search -> identify sorted half
TimeMap -> last timestamp <= query
Median two arrays -> binary search partition count
```

---

# Common Bugs

## Bug 1: Mixing templates

Example:

```python
while l < r:
    mid = (l + r) // 2
    l = mid
```

This mixes last-true movement with a lower-mid calculation and can infinite loop.

---

## Bug 2: Forgetting the final candidate

With exact search, use:

```python
while l <= r:
```

not:

```python
while l < r:
```

unless you intentionally do a final candidate check.

---

## Bug 3: No branch moves

Every loop path must update `l`, `r`, or return.

If none of the conditions fire, you get TLE.

---

## Bug 4: Returning index instead of value

Example: Find Minimum in Rotated Sorted Array wants:

```python
return nums[l]
```

not:

```python
return l
```

---

## Bug 5: Confusing counts with indices

In Median of Two Sorted Arrays:

```text
from1 is a count, not an index.
left = from1 - 1
right = from1
```

---

## Bug 6: Updating search bounds with the wrong variable

In Median of Two Sorted Arrays:

```text
You binary search from1.
So l/r must update using from1, not from2.
```

---

# Final Mental Rules

```text
Binary search is about maintaining an invariant.

Exact search:
target is inside [l, r] if it exists.

First true:
answer is the first place condition becomes True.

Last true:
answer is the last place condition remains True.

Avoid loops:
with while l < r,
never round down mid with l = mid,
never round up mid with r = mid.
```
