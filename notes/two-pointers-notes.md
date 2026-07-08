# Two Pointers — Problem Solving Notes

## Core Idea

Two pointers problems are about using structure in the input to avoid checking every pair, window, or boundary.

The main question is:

```text
Can I move one pointer in a way that safely eliminates choices?
```

Two pointers often works when:
- the array is sorted
- you need a pair/triplet
- you are comparing left and right boundaries
- the answer depends on a window or interval
- moving one side gives you predictable information

Mental rule:

```text
Do not just move pointers randomly.
Move the pointer whose current value/boundary is limiting the answer.
```

---

# Main Patterns

## 1. Opposite-End Pointers

Use when you have a sorted array or a boundary problem.

Common for:
- Two Sum II
- Container With Most Water
- Trapping Rain Water

Shape:

```python
l, r = 0, len(nums) - 1

while l < r:
    # use nums[l], nums[r]

    if condition:
        l += 1
    else:
        r -= 1
```

Mental question:

```text
Which side can I move while safely discarding the current possibility?
```

---

## 2. Sorted Two-Sum Pattern

Use when the array is sorted and you need two numbers that hit a target.

Common for:
- Two Sum II
- Inner loop of 3Sum

Logic:

```text
If nums[l] + nums[r] is too small, move l right.
If nums[l] + nums[r] is too large, move r left.
```

Why?

```text
Sorted order tells you moving left right increases the sum.
Moving right left decreases the sum.
```

Mental rule:

```text
Sorted array + pair sum target -> opposite pointers.
```

---

## 3. Fixed Index + Two Pointers

Use when you need triplets.

Common for:
- 3Sum

Pattern:
1. Sort the array.
2. Fix one index `i`.
3. Use two pointers on the remaining suffix.
4. Skip duplicates.

Shape:

```python
nums.sort()

for i in range(len(nums) - 2):
    if i > 0 and nums[i] == nums[i - 1]:
        continue

    l, r = i + 1, len(nums) - 1

    while l < r:
        total = nums[i] + nums[l] + nums[r]

        if total < 0:
            l += 1
        elif total > 0:
            r -= 1
        else:
            res.append([nums[i], nums[l], nums[r]])

            l += 1
            r -= 1

            while l < r and nums[l] == nums[l - 1]:
                l += 1

            while l < r and nums[r] == nums[r + 1]:
                r -= 1
```

Mental rule:

```text
3Sum = sort + fix one number + two-sum on the rest.
```

---

## 4. Boundary-Limited Area

Use when the answer depends on two boundaries.

Common for:
- Container With Most Water
- Trapping Rain Water

For Container With Most Water:

```text
area = width * min(left_height, right_height)
```

The shorter side limits the area.

So move the shorter side:

```text
If left is shorter, moving right cannot improve the height limit.
Move left instead.
```

Mental rule:

```text
Move the limiting boundary.
```

---

## 5. Left Max / Right Max

Use when water or capacity at each index depends on the best boundary on both sides.

Common for:
- Trapping Rain Water

Water above index `i`:

```text
min(left_max, right_max) - height[i]
```

The key question:

```text
When is it safe to compute water at one side?
```

Two-pointer invariant:

```text
left_max = tallest wall seen so far from the left
right_max = tallest wall seen so far from the right
```

If:

```text
left_max <= right_max
```

then the left side is the limiting side, so water at `left` is determined.

If:

```text
right_max < left_max
```

then the right side is the limiting side, so water at `right` is determined.

Mental rule:

```text
Process the side with the smaller max, because that side determines the water level.
```

---

# General Things Learned

## 1. Sorted order gives safe movement

In sorted pair-sum problems:

```text
sum too small -> move left pointer right
sum too large -> move right pointer left
```

You are not guessing. The sorted order proves the move is safe.

---

## 2. Duplicates should be skipped by value, not index

For 3Sum, after finding a valid triplet, skip repeated values.

After moving `l` right:

```python
while l < r and nums[l] == nums[l - 1]:
    l += 1
```

After moving `r` left:

```python
while l < r and nums[r] == nums[r + 1]:
    r -= 1
```

Mental rule:

```text
After moving left pointer right, compare to the value behind it.
After moving right pointer left, compare to the value ahead of it.
```

Also skip duplicate fixed values:

```python
if i > 0 and nums[i] == nums[i - 1]:
    continue
```

Mental note:

```text
Skip duplicate values, not duplicate indices.
```

---

## 3. Always move pointers after recording an answer

In two-pointer loops, if you find a valid pair/triplet and do not move either pointer, you may create an infinite loop.

Example bug:

```python
res.append(...)
# forgot to move l or r
```

Mental rule:

```text
Every path through a while pointer loop must make progress.
```

---

## 4. Some problems are 1-indexed

Two Sum II asks for 1-indexed positions.

So return:

```python
[l + 1, r + 1]
```

not:

```python
[l, r]
```

Mental note:

```text
Read output indexing carefully.
```

---

## 5. Water problems are about safety

For Trapping Rain Water, the hard part is not calculating water. The hard part is knowing when it is safe to move a pointer.

Key idea:

```text
Water at index i depends on min(best wall left, best wall right).
```

Two-pointer safety:

```text
If left_max <= right_max, the left side's water level is known.
If right_max < left_max, the right side's water level is known.
```

---

# Problem-by-Problem Breakdown

## 167. Two Sum II — Input Array Is Sorted

Core pattern:

```text
sorted two-sum with opposite pointers
```

Overarching idea:
- Array is sorted.
- Use left and right pointers.
- Compare current sum to target.
- Move pointer based on whether the sum is too small or too large.

Logic:

```python
l, r = 0, len(numbers) - 1

while l < r:
    total = numbers[l] + numbers[r]

    if total < target:
        l += 1
    elif total > target:
        r -= 1
    else:
        return [l + 1, r + 1]
```

Important:
- The problem wants 1-indexed answers.

Mental note:

```text
Sorted pair sum:
too small -> move left right
too large -> move right left
answer is 1-indexed
```

Complexity:
- Time: `O(n)`
- Extra space: `O(1)`

---

## 15. 3Sum

Core pattern:

```text
sort + fixed index + two pointers
```

Overarching idea:
- Need unique triplets that sum to zero.
- Sort the array.
- Fix one value.
- Use two pointers to find pairs that sum to the opposite value.

Key idea:

```text
target = -nums[i]
```

Then find two numbers after `i` that sum to `target`.

Duplicate handling is the hardest part:
1. Skip duplicate fixed `i` values.
2. After finding a valid triplet, move both pointers.
3. Skip duplicate left values.
4. Skip duplicate right values.

Correct right-skip detail:

```python
while l < r and nums[r] == nums[r + 1]:
    r -= 1
```

because after moving `r` left, the value you just used is now at `r + 1`.

Mental note:

```text
3Sum's main challenge is duplicate skipping.
Skip duplicate values, not duplicate indices.
```

Complexity:
- Time: `O(n^2)`
- Extra space: `O(1)` ignoring output

Optional cleanup:
- Use `for i in range(len(nums) - 2)`.
- Break early if `nums[i] > 0`.

---

## 11. Container With Most Water

Core pattern:

```text
opposite pointers + move smaller boundary
```

Overarching idea:
- Container area is determined by width and the shorter height.
- Start with widest possible container.
- Move the pointer at the shorter line.

Area:

```python
area = (r - l) * min(height[l], height[r])
```

Why move the smaller side?

```text
The smaller side limits the current area.
Moving the taller side inward only reduces width while keeping the same limiting smaller side.
So it cannot improve the answer.
```

Mental note:

```text
Move the smaller one because it is the limiting boundary.
```

Complexity:
- Time: `O(n)`
- Extra space: `O(1)`

---

## 42. Trapping Rain Water

Core pattern:

```text
two pointers + left_max/right_max
```

Overarching idea:
- Water at each index depends on the shorter of the tallest wall to the left and tallest wall to the right.
- Use two pointers to avoid storing full left/right arrays.

Water formula:

```text
water[i] = min(left_max, right_max) - height[i]
```

Two-pointer variables:

```python
l, r = 0, len(height) - 1
left_max = height[l]
right_max = height[r]
water = 0
```

Invariant:

```text
left_max = tallest wall seen so far from the left up to l
right_max = tallest wall seen so far from the right down to r
```

Movement rule:

```text
If left_max <= right_max, process left and move l.
Otherwise, process right and move r.
```

Why this is safe:

```text
If left_max <= right_max, there is already a right boundary tall enough.
So the left side determines the water level at l.
```

Similarly:

```text
If right_max < left_max, there is already a left boundary tall enough.
So the right side determines the water level at r.
```

Mental note:

```text
Think about the water at each index and when it is safe to move.
Process the side with the smaller max.
```

Complexity:
- Time: `O(n)`
- Extra space: `O(1)`

---

# Quick Pattern Table

| Problem | Pattern | Key Idea |
|---|---|---|
| Two Sum II | Sorted opposite pointers | Move based on sum compared to target |
| 3Sum | Fix one + two pointers | Sort and skip duplicate values |
| Container With Most Water | Boundary area | Move the shorter wall |
| Trapping Rain Water | Smaller max side | Water is limited by min(left_max, right_max) |

---

# Two Pointers Checklist

Before coding, ask:

```text
1. Is the array sorted, or should I sort it?
2. Am I looking for a pair, triplet, window, or boundary?
3. What does the left pointer represent?
4. What does the right pointer represent?
5. Which pointer move is safe, and why?
6. Does every branch of the loop move a pointer?
7. Do I need to skip duplicates?
8. Am I skipping duplicate values, not indices?
9. Is the output 0-indexed or 1-indexed?
10. What invariant makes the pointer movement correct?
```

Core trigger summary:

```text
Sorted pair sum -> left/right pointers
3Sum -> sort, fix one value, two-sum on suffix
Container area -> move shorter boundary
Rain water -> process side with smaller max
Duplicates -> skip adjacent equal values after sorting
```
