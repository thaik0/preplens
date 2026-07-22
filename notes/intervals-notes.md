# Intervals Notes

## Core Ideas

Interval problems often become much easier after sorting.

The first question to ask is:

```text
Am I combining intervals, selecting intervals, or tracking active intervals?
```

Typical choices:

```text
Combine intervals      -> sort by start
Check conflicts        -> sort by start
Select compatible ones -> sort by end
Track active intervals -> sort by start + min-heap of ends
```

---

## General Overlap Rules

For intervals:

```text
[a_start, a_end]
[b_start, b_end]
```

General overlap condition:

```python
a_start <= b_end and b_start <= a_end
```

If intervals are already sorted by start, this usually simplifies to:

```python
current_start <= previous_end
```

Boundary convention matters.

In most LeetCode interval problems:

```text
[1, 4] and [4, 5]
```

count as overlapping for merging.

For meeting scheduling:

```text
[1, 3] and [3, 5]
```

do not overlap because one meeting ends exactly when the next begins.

---

# 56. Merge Intervals

Sort intervals by start time.

```python
intervals.sort()
```

Then compare each interval to the last interval in the result.

```python
class Solution:
    def merge(self, intervals: list[list[int]]) -> list[list[int]]:
        intervals.sort()
        result = []

        for start, end in intervals:
            if result and result[-1][1] >= start:
                result[-1][1] = max(result[-1][1], end)
            else:
                result.append([start, end])

        return result
```

Main invariant:

```text
result contains all merged intervals processed so far.
```

If the current interval overlaps the last result interval:

```python
result[-1][1] = max(result[-1][1], end)
```

Otherwise, start a new merged interval.

Complexity:

```text
Time:  O(n log n)
Space: O(n) for output
```

### In-Place Follow-Up

Use a write pointer and reuse the original array.

```python
intervals.sort()
write = 0

for read in range(1, len(intervals)):
    if intervals[read][0] <= intervals[write][1]:
        intervals[write][1] = max(
            intervals[write][1],
            intervals[read][1]
        )
    else:
        write += 1
        intervals[write] = intervals[read]

del intervals[write + 1:]
return intervals
```

Extra working space is `O(1)` ignoring sorting internals.

---

# 57. Insert Interval

Avoid nested loops.

Break the problem into three phases:

```text
1. Before
2. Overlap
3. After
```

```python
class Solution:
    def insert(
        self,
        intervals: list[list[int]],
        newInterval: list[int]
    ) -> list[list[int]]:
        result = []
        i = 0
        new_start, new_end = newInterval

        while i < len(intervals) and intervals[i][1] < new_start:
            result.append(intervals[i])
            i += 1

        while i < len(intervals) and intervals[i][0] <= new_end:
            new_start = min(new_start, intervals[i][0])
            new_end = max(new_end, intervals[i][1])
            i += 1

        result.append([new_start, new_end])

        while i < len(intervals):
            result.append(intervals[i])
            i += 1

        return result
```

Main takeaway:

```text
Before intervals end before new_start.
Overlap intervals start before or at new_end.
After intervals begin after new_end.
```

Complexity:

```text
Time:  O(n)
Space: O(n) for output
```

---

# 435. Non-overlapping Intervals

Do not merge intervals.

The goal is:

```text
Keep the maximum number of non-overlapping intervals.
```

Equivalent:

```text
Remove the minimum number of intervals.
```

Sort by end time:

```python
intervals.sort(key=lambda x: x[1])
```

Why?

```text
Keeping the interval that ends earliest leaves the most room for future intervals.
```

```python
class Solution:
    def eraseOverlapIntervals(self, intervals: list[list[int]]) -> int:
        intervals.sort(key=lambda x: x[1])

        removals = 0
        prev_end = intervals[0][1]

        for start, end in intervals[1:]:
            if start < prev_end:
                removals += 1
            else:
                prev_end = end

        return removals
```

Interpretation:

```text
If overlap:
    remove current interval
    keep earlier-ending interval
    boundary stays unchanged

If no overlap:
    keep current interval
    move boundary to current end
```

Important boundary:

```python
start < prev_end
```

not `<=`, because touching intervals are allowed.

Complexity:

```text
Time:  O(n log n)
Space: O(1) extra, ignoring sorting internals
```

---

# 252. Meeting Rooms

Sort by start time.

Then compare neighboring meetings.

```python
class Solution:
    def canAttendMeetings(self, intervals: list[Interval]) -> bool:
        intervals.sort(key=lambda x: x.start)

        for i in range(1, len(intervals)):
            if intervals[i - 1].end > intervals[i].start:
                return False

        return True
```

Why only neighbors?

```text
After sorting by start, if an interval overlaps any earlier interval,
it must overlap the immediately previous interval.
```

Complexity:

```text
Time:  O(n log n)
Space: O(1) extra, ignoring sorting internals
```

### Bounded-Range Follow-Up

If meeting times come from a small fixed range, use a difference array.

```python
timeline[start] += 1
timeline[end] -= 1
```

Scan cumulative active meetings.

If active count exceeds `1`, meetings overlap.

This is:

```text
O(n + R)
```

where `R` is the time range.

If `R` is fixed and small, this is effectively linear time and constant space.

---

# 253. Meeting Rooms II

The answer is:

```text
Maximum number of meetings happening at the same time.
```

Sort by start time.

Use a min-heap of room end times.

```python
intervals.sort(key=lambda x: x.start)
heap = []

for interval in intervals:
    if heap and interval.start >= heap[0]:
        heapq.heappop(heap)

    heapq.heappush(heap, interval.end)

return len(heap)
```

Interpretation:

```text
heap root = earliest room to become free
```

For each meeting:

```text
If start >= earliest end:
    reuse that room
    pop one end time

Otherwise:
    allocate a new room

Push current meeting end
```

The heap size is nondecreasing in this version:

```text
No room free -> push only -> heap grows
Room free    -> pop then push -> size stays the same
```

So the final heap size equals the maximum number of rooms ever allocated.

Complexity:

```text
Time:  O(n log n)
Space: O(n)
```

### Active-Meetings Variant

Pop every finished meeting:

```python
while heap and heap[0] <= interval.start:
    heapq.heappop(heap)

heapq.heappush(heap, interval.end)
max_rooms = max(max_rooms, len(heap))
```

In this version:

```text
heap size = meetings active right now
```

so it can grow and shrink, and you explicitly track the maximum.

---

# 1851. Minimum Interval to Include Each Query

Naive approach:

```text
For every query, scan every interval.
```

Too slow:

```text
O(nm)
```

Better approach:

```text
Sort intervals by start.
Sort queries by value.
Sweep queries from smallest to largest.
```

Use a min-heap ordered by interval size.

Heap entry:

```python
(size, end)
```

Algorithm:

```python
class Solution:
    def minInterval(
        self,
        intervals: list[list[int]],
        queries: list[int]
    ) -> list[int]:
        intervals.sort()
        sorted_queries = sorted(
            (query, index)
            for index, query in enumerate(queries)
        )

        heap = []
        answer = [-1] * len(queries)
        i = 0

        for query, original_index in sorted_queries:
            while i < len(intervals) and intervals[i][0] <= query:
                start, end = intervals[i]
                size = end - start + 1
                heapq.heappush(heap, (size, end))
                i += 1

            while heap and heap[0][1] < query:
                heapq.heappop(heap)

            if heap:
                answer[original_index] = heap[0][0]

        return answer
```

Why it works:

```text
Only intervals with start <= query can contain query.
Intervals with end < query are expired.
The smallest remaining interval is at the heap root.
```

This uses lazy deletion:

```text
Expired intervals buried deeper in the heap do not matter yet.
Remove them only when they reach the root.
```

Complexity:

```text
Time:  O((n + m) log(n + m))
Space: O(n + m)
```

where:

```text
n = number of intervals
m = number of queries
```

---

# Sorting Patterns to Remember

## Sort by Start

Use when:

- merging intervals
- inserting intervals
- checking conflicts
- tracking active intervals
- sweeping queries through intervals

```python
intervals.sort(key=lambda x: x[0])
```

or simply:

```python
intervals.sort()
```

for list intervals.

## Sort by End

Use when:

- maximizing the number of non-overlapping intervals
- minimizing removals
- greedy scheduling

```python
intervals.sort(key=lambda x: x[1])
```

---

# Lambda Reminder

```python
intervals.sort(key=lambda x: x[1])
```

means:

```text
Sort each interval using its end value.
```

Equivalent to:

```python
def get_end(interval):
    return interval[1]

intervals.sort(key=get_end)
```

Python `key=` asks:

```text
What value should be used to rank each item?
```

---

# Key Interview Takeaways

```text
1. Sorting is usually the first thing to consider.
2. Sort by start for combining or sweeping.
3. Sort by end for greedy interval selection.
4. Watch whether touching endpoints count as overlap.
5. Use before / overlap / after phases for insertion.
6. Use a min-heap of end times for active-resource problems.
7. Sort both intervals and queries for offline query problems.
8. Lazy deletion is often enough when only the heap root matters.
```

A strong interview framing:

> I’ll first decide whether this is a combining, selecting, or active-interval problem. That determines whether I should sort by start, sort by end, or pair sorting with a heap.
