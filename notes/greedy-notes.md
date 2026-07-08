# Greedy — Problem Solving Notes

## Core Idea

Greedy problems are about keeping the **right summary of the past** so you do not have to try every possible choice.

Brute force asks:

```text
Can I try every option?
```

Greedy asks:

```text
What information is enough to make the next safe decision?
```

The hard part is usually finding the **invariant**.

A greedy invariant is a sentence like:

```text
If this current choice fails, then a whole group of other choices can be skipped.
```

or:

```text
This variable always stores the best/farthest/most restrictive boundary seen so far.
```

---

## Main Greedy Patterns

## 1. Running Best / Harmful Prefix

Use this when a previous accumulated value can either help or hurt the future.

Common for:
- Maximum Subarray

Mental question:

```text
Is the previous state helping me or hurting me?
```

For Maximum Subarray:

```text
If the running sum becomes negative, carrying it forward only hurts future subarrays.
```

So reset the running sum when it becomes harmful.

---

## 2. Farthest Reach

Use this when you need to know whether positions are reachable.

Common for:
- Jump Game

Mental question:

```text
Among everything I can reach so far, what is the farthest I can extend my reach?
```

Core idea:

```python
farthest = max(farthest, i + nums[i])
```

If you ever reach an index beyond `farthest`, then that index is impossible to reach.

---

## 3. Current Window / Next Window

Use this when one “move” covers a range of choices, and you need the minimum number of moves.

Common for:
- Jump Game II

Mental variables:

```text
current_end = farthest index reachable with the current number of jumps
farthest = farthest index reachable with one more jump
```

Important:

```text
A jump is not triggered when farthest improves.
A jump is triggered when you finish scanning the current reachable window.
```

Core rule:

```text
When i == current_end, you must commit one jump and move the window to farthest.
```

---

## 4. Reset After Failure

Use this when a failed candidate start tells you that many future starts are impossible too.

Common for:
- Gas Station

Mental question:

```text
If my current start fails at position i, what does that tell me about starts between start and i?
```

Greedy invariant:

```text
If tank becomes negative at i, no station from current_start through i can be a valid start.
```

So reset:

```python
start = i + 1
tank = 0
```

Also track global feasibility:

```text
total surplus >= 0 means some solution exists.
total surplus < 0 means impossible.
```

---

## 5. Boundary Tracking

Use this when a group or partition must include all occurrences of something seen so far.

Common for:
- Partition Labels

Mental variable:

```text
end = farthest last occurrence of any character in the current partition
```

As you scan:

```python
end = max(end, last[c])
```

When:

```python
i == end
```

the partition is safe to cut.

Mental rule:

```text
A partition cannot end until every character inside it has had its final occurrence.
```

---

## 6. Filter Useless Candidates

Use this when some options can never help because they violate the target.

Common for:
- Merge Triplets to Form Target Triplet

Mental question:

```text
Can this candidate ever be useful, or does it already exceed the target?
```

For triplets:

```text
If a triplet exceeds the target in any coordinate, it can never be used.
```

Because merging takes coordinate-wise max, an oversized coordinate cannot be undone.

After filtering safe triplets, check whether each target coordinate can be achieved.

---

## 7. Smallest-First Construction

Use this when the smallest remaining item is forced to belong in a particular structure.

Common for:
- Hand of Straights

Mental question:

```text
If x is the smallest remaining card, where can it go?
```

It must start a group:

```text
x, x + 1, x + 2, ...
```

So use a frequency counter and repeatedly form groups starting from the smallest remaining card.

Important Python note:

```python
count[x] -= 1
```

A `Counter` can be subtracted from, but you must still check that needed cards exist.

---

## 8. Range of Possible States

Use this when there are many possible states, but you can compress them into a min/max range.

Common for:
- Valid Parenthesis String

Mental variables:

```text
left_min = minimum possible number of unmatched "("
left_max = maximum possible number of unmatched "("
```

For each character:
- `"("` increases both.
- `")"` decreases both.
- `"*"` can be `"("`, `")"`, or empty, so it expands the range.

Important:
- `left_min` cannot go below `0`.
- If `left_max` goes below `0`, too many closing parentheses exist, so return `False`.
- At the end, valid if `left_min == 0`.

Mental rule:

```text
Instead of tracking every possible open count, track the range of possible open counts.
```

---

# General Things Learned

## 1. Greedy is about compressed state

The key question is:

```text
What can I remember that makes all previous details unnecessary?
```

Examples:

```text
Jump Game: farthest reachable index
Jump Game II: current jump boundary and next farthest reach
Gas Station: total surplus and current tank
Partition Labels: farthest last occurrence
Valid Parenthesis String: min/max possible open counts
```

---

## 2. Count the right event

For Jump Game II, the main trap is counting improvements instead of jumps.

Wrong idea:

```text
farthest improved, so jumps += 1
```

Correct idea:

```text
I finished scanning the current reachable window, so jumps += 1
```

Mental rule:

```text
A jump means moving from one reachable window to the next.
```

---

## 3. Failure can eliminate many choices

Gas Station teaches this pattern clearly:

```text
If start fails at station i, then every start between start and i fails too.
```

This is what turns brute force into greedy.

Mental rule:

```text
When a candidate fails, ask whether that failure eliminates a whole block of candidates.
```

---

## 4. Last occurrence maps are powerful

For string partitioning problems, precomputing last positions can turn a nested search into one pass.

For Partition Labels:

```python
last = {c: i for i, c in enumerate(s)}
```

Then scan once while maintaining the current partition boundary.

Mental rule:

```text
If a decision depends on future occurrences, precompute the last occurrence.
```

---

## 5. Greedy often starts with sorting or counting

Some greedy problems need structure first:
- Sort the input.
- Count frequencies.
- Build last occurrence map.
- Build a frequency bucket.

Hand of Straights uses a counter because we care about how many of each card remain.

Top K Frequent can use:
- heap
- bucket sort

Bucket idea:

```text
counts[frequency] = all numbers with that frequency
```

Then scan frequencies from high to low.

---

# Problem-by-Problem Breakdown

## 51. N-Queens

This was mainly a backtracking problem, but one useful implementation note came up.

When saving a board:

```python
["".join(row) for row in board]
```

This converts a 2D board into a list of row strings.

Mental note:

```text
For board output, build a list of strings from the rows.
```

N-Queens also reinforced this general idea:

```text
Use sets to track constraints instead of marking every attacked square.
```

For N-Queens:

```python
cols = set()
pos_diag = set()  # r + c
neg_diag = set()  # r - c
```

---

## 53. Maximum Subarray

Core pattern:

```text
running best / harmful prefix
```

Overarching idea:
- Keep a running sum.
- If the running sum becomes negative, it hurts any future subarray.
- Restart from the current number when the previous sum is harmful.

Mental question:

```text
Is my previous state helping or hurting the next subarray?
```

Invariant:

```text
current_sum is the best subarray sum ending at the current index.
best is the best subarray sum seen overall.
```

Mental note:

```text
If the prefix is negative, drop it.
```

---

## 55. Jump Game

Core pattern:

```text
farthest reach
```

Overarching idea:
- You do not need to try every path.
- Track the farthest index reachable so far.
- If the current index is beyond farthest, it is unreachable.

Core update:

```python
farthest = max(farthest, i + nums[i])
```

Mental question:

```text
Can I reach this index?
If yes, how far can I now reach?
```

Mental note:

```text
Jump Game I = track the farthest reachable index.
```

---

## 45. Jump Game II

Core pattern:

```text
current jump window / next farthest window
```

Overarching idea:
- Need minimum jumps.
- A jump covers a range of reachable indices.
- While scanning the current range, compute the farthest next range.
- Increment jumps only when you finish the current range.

Variables:

```python
jumps = 0
current_end = 0
farthest = 0
```

Update idea:

```python
farthest = max(farthest, i + nums[i])

if i == current_end:
    jumps += 1
    current_end = farthest
```

Important:
- Loop to `len(nums) - 1`, because you do not need to jump from the last index.
- Return when `current_end >= len(nums) - 1`.

Mental note:

```text
Think about what a jump actually means.
A jump is committed when the current reachable window ends.
```

---

## 134. Gas Station

Core pattern:

```text
reset after failure
```

Overarching idea:
- Brute force tries every possible start and simulates the route.
- Greedy uses failures to skip whole blocks of starts.

Variables:

```python
total = 0
tank = 0
start = 0
```

For each station:

```python
diff = gas[i] - cost[i]
total += diff
tank += diff
```

If `tank < 0`:

```python
start = i + 1
tank = 0
```

Why this works:

```text
If starting at current_start fails at i,
then no station from current_start through i can be a valid start.
```

At the end:
- If `total < 0`, return `-1`.
- Otherwise, return `start`.

Mental note:

```text
Think about what a fail tells you.
Failure lets you skip a whole segment.
```

---

## 763. Partition Labels

Core pattern:

```text
last occurrence boundary
```

Overarching idea:
- Each character must appear in at most one partition.
- A partition cannot end until all characters inside it have had their final occurrence.

Precompute:

```python
last = {c: i for i, c in enumerate(s)}
```

Scan while maintaining:

```python
end = max(end, last[c])
```

When:

```python
i == end
```

cut the partition.

Mental note:

```text
Make the last-occurrence map so the scan becomes O(n).
```

Invariant:

```text
end is the farthest last occurrence of any character seen in the current partition.
```

---

## 1899. Merge Triplets to Form Target Triplet

Core pattern:

```text
filter useless candidates
```

Overarching idea:
- Merging triplets uses coordinate-wise max.
- If a triplet exceeds the target in any coordinate, it can never be useful.
- A too-large coordinate cannot be undone.

Skip triplets where:

```python
x > tx or y > ty or z > tz
```

For remaining safe triplets, check whether each target coordinate appears:

```python
if x == tx: found_x = True
if y == ty: found_y = True
if z == tz: found_z = True
```

Return:

```python
found_x and found_y and found_z
```

Mental note:

```text
Think about when triplets are useless.
Safe triplets can be merged without overshooting target.
```

---

## 846. Hand of Straights

Core pattern:

```text
smallest-first construction with counts
```

Overarching idea:
- Sort cards or process them in increasing order.
- If `x` is the smallest remaining card, it must start a group.
- Then you need `x, x+1, ..., x+groupSize-1`.

Use a counter:

```python
count = Counter(hand)
```

For each card in sorted order:
- If `count[x] == 0`, skip.
- Otherwise, try to build a group starting at `x`.
- Decrement counts for each needed card.

Mental note:

```text
The smallest remaining card is forced to start a group.
Counter values can be subtracted from.
```

Important:
- If `len(hand) % groupSize != 0`, return `False`.
- If any needed card is missing or has count `0`, return `False`.

---

## 678. Valid Parenthesis String

Core pattern:

```text
range of possible open counts
```

Overarching idea:
- `*` can act as `"("`, `")"`, or empty.
- Instead of trying every interpretation, track the range of possible unmatched left parentheses.

Variables:

```python
left_min = 0
left_max = 0
```

For each character:

```text
"(":
    left_min += 1
    left_max += 1

")":
    left_min -= 1
    left_max -= 1

"*":
    left_min -= 1   # if star is ")"
    left_max += 1   # if star is "("
```

Clamp:

```python
left_min = max(left_min, 0)
```

If:

```python
left_max < 0
```

return `False`, because even using every `*` as `"("` cannot prevent too many closing parentheses.

At the end:

```python
return left_min == 0
```

Mental note:

```text
Track min and max possible unmatched left parentheses.
Use "*" to widen the range.
```

---

# Quick Pattern Table

| Problem | Greedy Pattern | Key Invariant |
|---|---|---|
| Maximum Subarray | Running best | Negative prefix hurts future subarrays |
| Jump Game | Farthest reach | Farthest is max reachable index so far |
| Jump Game II | Current window | Jump when current window ends |
| Gas Station | Reset after failure | Failed segment contains no valid start |
| Partition Labels | Boundary tracking | End is farthest last occurrence seen |
| Merge Triplets | Filter candidates | Oversized triplets can never help |
| Hand of Straights | Smallest-first | Smallest remaining card must start a group |
| Valid Parenthesis String | State range | Possible open counts are between min and max |

---

# Greedy Checklist

Before coding, ask:

```text
1. What brute-force choices would I normally try?
2. Can I summarize all previous choices with one variable or boundary?
3. What does a failed choice eliminate?
4. What is the invariant?
5. Am I tracking farthest reach, current window, running surplus, last occurrence, counts, or a possible range?
6. Do I need sorting, counts, or last positions first?
7. When exactly do I commit the greedy choice?
8. What condition proves impossible?
```

Core trigger summary:

```text
Harmful prefix -> reset running sum
Reachability -> farthest reachable index
Minimum jumps -> current window and next farthest
Circular gas route -> total surplus + reset failed segment
String partitions -> last occurrence boundary
Coordinate merge -> ignore oversized candidates
Consecutive groups -> smallest remaining item is forced
Wildcard parentheses -> min/max possible open counts
