# Heaps / Priority Queue Notes

## Core Idea

A heap is a partially ordered tree-based data structure used to repeatedly access the smallest or largest element efficiently.

Python's `heapq` implements a **min-heap**:

```python
import heapq

heap = []
heapq.heappush(heap, 5)
heapq.heappush(heap, 2)
heapq.heappush(heap, 8)

heap[0]                 # smallest element
heapq.heappop(heap)     # removes and returns smallest element
```

Important distinction:

```text
A heap is not fully sorted.
It only guarantees that each parent is <= its children in a min-heap.
```

Therefore:

```python
heap[0]                 # meaningful: smallest element
heap[len(heap) // 2]    # not necessarily the median
heap[-1]                # not necessarily the largest
```

Repeatedly calling `heappop` produces elements in sorted order because the heap repairs itself after every pop.

---

## Min-Heap vs. Max-Heap

Python only provides a min-heap directly.

To simulate a max-heap, negate values:

```python
max_heap = []

heapq.heappush(max_heap, -5)
heapq.heappush(max_heap, -2)
heapq.heappush(max_heap, -8)

largest = -heapq.heappop(max_heap)
```

Conceptually:

```text
stored values: -8, -5, -2
smallest stored value: -8
actual largest value: 8
```

---

## Important Operations

### `heapq.heapify`

Transforms an existing list into a heap:

```python
nums = [5, 2, 8, 1]
heapq.heapify(nums)
```

Complexity:

```text
O(n)
```

It is faster than pushing all `n` values individually, which would cost `O(n log n)`.

### `heapq.heappush`

```python
heapq.heappush(heap, value)
```

Complexity: `O(log n)`

### `heapq.heappop`

```python
value = heapq.heappop(heap)
```

Complexity: `O(log n)`

### `heapq.heapreplace`

```python
heapq.heapreplace(heap, value)
```

It removes the root and inserts the new value in one operation.

Complexity: `O(log n)`

This is usually slightly faster in practice than separate `heappop` and `heappush`, but it is not asymptotically faster.

Use it only when the heap is non-empty and you definitely want to replace the root.

### `heapq.heappushpop`

```python
removed = heapq.heappushpop(heap, value)
```

Pushes a value and then pops the smallest value. This can be useful when maintaining a fixed-size heap.

---

# Common Heap Patterns

## Pattern 1: Keep the Top `k` Elements

To keep the `k` largest elements seen so far, maintain a min-heap of size `k`.

```python
heap = []

for num in nums:
    heapq.heappush(heap, num)

    if len(heap) > k:
        heapq.heappop(heap)
```

At the end, `heap[0]` is the `k`th largest element.

Why it works:

```text
The heap stores only the k largest elements seen so far.
The smallest among those k elements is the kth largest overall.
```

Complexity:

```text
Time:  O(n log k)
Space: O(k)
```

## Pattern 2: Keep the `k` Smallest Elements

Use a max-heap of size `k`. Because Python has only a min-heap, store negated values.

```python
heap = []

for value in values:
    heapq.heappush(heap, -value)

    if len(heap) > k:
        heapq.heappop(heap)
```

The heap represents the `k` smallest values, and its root represents the largest among those `k`.

## Pattern 3: Merge Multiple Sorted Sources

When several lists are individually sorted, push one candidate from each source into a heap.

Heap entry often stores:

```python
(value, source_id, index)
```

After popping one value, push the next value from the same source.

This is called a **k-way merge**.

Used in:

- Merge K Sorted Lists
- Design Twitter news feed
- Merging sorted files or streams

## Pattern 4: Scheduling by Priority

Use a heap when you repeatedly need the currently most important task.

Examples:

- most frequent remaining task
- earliest deadline
- smallest processing time
- largest reward
- nearest point

Sometimes a second structure is needed for temporarily unavailable items, such as a cooldown queue.

## Pattern 5: Maintain a Dynamic Median

Use two heaps:

```text
small = max-heap containing lower half
large = min-heap containing upper half
```

Maintain:

```text
1. Every value in small <= every value in large
2. Their sizes differ by at most 1
```

Then the median is at the boundary:

```text
max(small) and min(large)
```

---

# Problem Notes

## 703. Kth Largest Element in a Stream

Maintain a min-heap of at most size `k`.

```python
class KthLargest:
    def __init__(self, k: int, nums: list[int]):
        self.k = k
        self.heap = nums
        heapq.heapify(self.heap)

        while len(self.heap) > k:
            heapq.heappop(self.heap)

    def add(self, val: int) -> int:
        heapq.heappush(self.heap, val)

        if len(self.heap) > self.k:
            heapq.heappop(self.heap)

        return self.heap[0]
```

Optimization with `heapreplace`:

```python
if len(self.heap) < self.k:
    heapq.heappush(self.heap, val)
elif val > self.heap[0]:
    heapq.heapreplace(self.heap, val)
```

This is only a constant-factor improvement.

Complexity:

```text
Add:   O(log k)
Space: O(k)
```

Main insight:

```text
Keep only the k largest values.
The smallest of those values is the kth largest.
```

---

## 1046. Last Stone Weight

Need to repeatedly remove the two largest stones.

Use a max-heap by negating values.

```python
heap = [-stone for stone in stones]
heapq.heapify(heap)

while len(heap) > 1:
    first = -heapq.heappop(heap)
    second = -heapq.heappop(heap)

    if first != second:
        heapq.heappush(heap, -(first - second))

return -heap[0] if heap else 0
```

Complexity:

```text
Time:  O(n log n)
Space: O(n)
```

---

## 973. K Closest Points to Origin

Distance comparison:

```python
distance = x * x + y * y
```

No square root is needed because squared distance preserves ordering.

### Option 1: Min-Heap of All Points

```python
heap = []

for i, (x, y) in enumerate(points):
    distance = x * x + y * y
    heap.append((distance, i))

heapq.heapify(heap)

answer = []
for _ in range(k):
    _, i = heapq.heappop(heap)
    answer.append(points[i])
```

Complexity:

```text
Time:  O(n + k log n)
Space: O(n)
```

### Option 2: Max-Heap of Size `k`

Keep only the `k` closest points.

```python
heap = []

for x, y in points:
    distance = x * x + y * y
    heapq.heappush(heap, (-distance, x, y))

    if len(heap) > k:
        heapq.heappop(heap)
```

Complexity:

```text
Time:  O(n log k)
Space: O(k)
```

Main insight:

```text
To keep the k smallest distances, maintain a max-heap of size k.
The farthest among the current k closest points sits at the root.
```

---

## 215. Kth Largest Element in an Array

### Heap Solution

Maintain a min-heap of size `k`.

```python
heap = []

for num in nums:
    heapq.heappush(heap, num)

    if len(heap) > k:
        heapq.heappop(heap)

return heap[0]
```

Complexity:

```text
Time:  O(n log k)
Space: O(k)
```

### Quickselect

Convert `kth largest` to sorted index:

```python
target = len(nums) - k
```

Expected complexity:

```text
Average: O(n)
Worst:   O(n^2)
Space:   O(1) with iterative implementation
```

Important direction rule:

```python
if pivot_index < target:
    search right
elif pivot_index > target:
    search left
else:
    return nums[pivot_index]
```

Randomizing the pivot reduces the chance of worst-case behavior.

### Counting / Bucket-Style Solution

If values lie in a small known range, count frequencies and scan from largest to smallest.

Complexity:

```text
Time:  O(n + R)
Space: O(R)
```

where `R` is the value range.

Use this only when `R` is small relative to `n`.

Example:

```text
n = 100,000 and R = 20,001 → reasonable
n = 100 and R = 20,000     → usually not the natural choice
```

---

## 621. Task Scheduler

### Heap + Cooldown Queue

Use:

```text
max_heap = available tasks ordered by remaining frequency
queue    = tasks currently cooling down
```

The cooldown queue stores:

```python
(ready_time, remaining_count)
```

Simulation idea:

```python
while max_heap or cooldown:
    time += 1

    if max_heap:
        run the most frequent available task
        if it still has copies:
            place it into cooldown

    if a cooldown task is ready:
        move it back into the heap
```

Complexity:

```text
Time:  O(T + m log u)
Space: O(u)
```

where:

```text
m = number of tasks
u = number of unique task types
T = total schedule length including idle time
```

### Mathematical Solution

Let:

```text
max_freq = largest task frequency
num_max  = number of tasks tied at max_freq
```

Formula:

```python
forced_length = (max_freq - 1) * (n + 1) + num_max
answer = max(len(tasks), forced_length)
```

Interpretation:

```text
The most frequent task creates the schedule skeleton.
Other tasks fill the gaps.
If enough tasks exist to eliminate idle time, len(tasks) wins.
```

For one max-frequency task, this is equivalent to:

```python
max_freq + (max_freq - 1) * n
```

---

## 355. Design Twitter

A class-based model is reasonable for extensibility:

```text
Twitter
User
Tweet
```

But LeetCode rewards the minimum data model needed for efficient operations.

A practical structure:

```python
self.tweets = defaultdict(list)
self.following = defaultdict(set)
self.time = 0
```

Store per-user tweets:

```python
self.tweets[userId].append((time, tweetId))
```

To build the feed:

```text
1. Consider user themself plus all followees.
2. Push each relevant user's latest tweet into a heap.
3. Pop the newest tweet.
4. Push that same user's previous tweet.
5. Stop after 10 tweets.
```

Heap entry:

```python
(-time, tweetId, userId, tweet_index)
```

This is a k-way merge across users' tweet lists.

Complexity:

```text
postTweet:    O(1)
follow:       O(1)
unfollow:     O(1)
getNewsFeed:  O(f log f + 10 log f)
```

where `f` is the number of relevant users.

Important design lesson:

```text
OOP can improve extensibility,
but the query pattern should determine the storage layout.
```

Avoid scanning one global tweet list for every feed request.

---

## 295. Find Median from Data Stream

A single heap does not work because a heap is not fully sorted.

A heap only gives efficient access to an extreme:

```text
min-heap → smallest
max-heap → largest
```

The median is not an extreme, so divide the data into two halves.

```python
class MedianFinder:
    def __init__(self):
        self.small = []  # max-heap via negatives
        self.large = []  # min-heap

    def addNum(self, num: int) -> None:
        if not self.small or num <= -self.small[0]:
            heapq.heappush(self.small, -num)
        else:
            heapq.heappush(self.large, num)

        if len(self.small) > len(self.large) + 1:
            value = -heapq.heappop(self.small)
            heapq.heappush(self.large, value)

        elif len(self.large) > len(self.small):
            value = heapq.heappop(self.large)
            heapq.heappush(self.small, -value)

    def findMedian(self) -> float:
        if len(self.small) > len(self.large):
            return float(-self.small[0])

        return (-self.small[0] + self.large[0]) / 2
```

Invariant:

```text
small has the same number of elements as large,
or one extra element.
```

Complexity:

```text
addNum:     O(log n)
findMedian: O(1)
Space:      O(n)
```

### Follow-Up: Values Restricted to `[0, 100]`

Use a frequency array:

```python
counts = [0] * 101
total = 0
```

Insertion:

```python
counts[num] += 1
total += 1
```

Find the median by scanning cumulative counts.

For both odd and even totals:

```python
left_target = (total + 1) // 2
right_target = total // 2 + 1
```

Complexity:

```text
addNum:     O(1)
findMedian: O(101) = O(1)
Space:      O(101) = O(1)
```

### Follow-Up: Massive Unbounded Stream

Exact median generally requires retaining enough information to recover order statistics.

Possible strategies:

```text
Exact:
- external-memory sorted runs
- B-tree or disk-backed order-statistics structure
- higher storage and I/O cost

Approximate:
- histogram
- reservoir sampling
- t-digest
- KLL sketch
- Greenwald–Khanna summary
```

Interview-level takeaway:

```text
Exact median requires more memory or external storage.
Approximate quantile sketches trade a small error for bounded memory.
```

---

# How to Recognize Heap Problems

Consider a heap when the problem asks for:

- repeated smallest or largest element
- top `k` or bottom `k`
- `k`th largest or smallest
- merge multiple sorted lists or streams
- dynamically maintain a median
- process tasks by priority
- repeatedly select the next best candidate
- maintain only a bounded number of best elements

Useful question:

```text
Do I repeatedly need the current minimum, maximum, or best candidate?
```

If yes, a heap is often appropriate.

---

# Common Mistakes

## Assuming the Heap Is Sorted

```python
heap[len(heap) // 2]
```

does not give the median. Only the root has a guaranteed global order property.

## Popping the Wrong Side

For `k` closest points:

```text
A min-heap pops closest first.
If you pop until only k remain, you leave the farthest points.
```

Use either:

- pop exactly `k` closest from a min-heap, or
- keep a max-heap of size `k`

## Forgetting Negation

For a max-heap:

```python
heapq.heappush(heap, -value)
value = -heapq.heappop(heap)
```

Be consistent when moving values between min-heaps and max-heaps.

## Using `remove` from a Heap

A heap does not efficiently remove arbitrary elements.

For deletion-heavy problems, consider:

- lazy deletion
- an indexed heap
- a balanced search tree
- a different data structure

## Ignoring Heap Size

The main optimization in top-`k` problems is not `heapreplace`.

It is:

```text
Keep the heap bounded to size k.
```

This changes operations from `O(log n)` to `O(log k)`.

---

# Complexity Cheat Sheet

```text
heapify                 O(n)
heappush                O(log n)
heappop                 O(log n)
heapreplace             O(log n)
heappushpop             O(log n)
peek at root            O(1)
build heap by n pushes  O(n log n)
top-k with size-k heap  O(n log k)
```

---

# Interview Summary

> A heap is a partially ordered structure that gives efficient access to one extreme. Python provides a min-heap, so I negate values for max-heap behavior. I use heaps for top-k selection, repeated priority decisions, merging sorted sources, scheduling, and maintaining a median with two heaps. The key optimization is often keeping the heap bounded to only the candidates I still need.
