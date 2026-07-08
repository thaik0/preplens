# Stack Notes

## Core Stack Idea

A stack is **LIFO**: last in, first out.

That matters because when something is pushed on top of another item, the lower item cannot be removed until everything above it is popped first.

This is why stack problems often let us store “state so far” at each push. When we pop, we automatically return to the previous state.

---

## 155. Min Stack

### Key idea

Because a stack is LIFO, each pushed item can remember the minimum value at the moment it was pushed.

Store pairs:

```python
(value, current_min)
```

Example:

```text
push 5 -> (5, 5)
push 2 -> (2, 2)
push 7 -> (7, 2)
push 1 -> (1, 1)
```

Then:

```python
top()    -> stack[-1][0]
getMin() -> stack[-1][1]
```

If the current minimum gets popped, the previous stack entry already remembers the previous minimum.

### Template

```python
class MinStack:

    def __init__(self):
        self.stack = []

    def push(self, val: int) -> None:
        curr_min = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, curr_min))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def getMin(self) -> int:
        return self.stack[-1][1]
```

### Complexity

```text
push: O(1)
pop: O(1)
top: O(1)
getMin: O(1)
space: O(n)
```

---

## 150. Evaluate Reverse Polish Notation

### Key idea

Use a stack for operands.

When you see a number, push it.  
When you see an operator, pop the two most recent numbers and apply the operator.

Important: order matters for subtraction and division.

```python
num2 = stack.pop()
num1 = stack.pop()
result = num1 op num2
```

### Division edge case

LeetCode wants division to truncate toward zero.

Python `//` floors toward negative infinity, so this is wrong for negative values:

```python
-3 // 2 == -2
```

Use:

```python
int(num1 / num2)
```

because this truncates toward zero.

### Template

```python
class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        stack = []
        ops = {"+", "-", "*", "/"}

        for token in tokens:
            if token not in ops:
                stack.append(int(token))
            else:
                num2 = stack.pop()
                num1 = stack.pop()

                if token == "+":
                    stack.append(num1 + num2)
                elif token == "-":
                    stack.append(num1 - num2)
                elif token == "*":
                    stack.append(num1 * num2)
                else:
                    stack.append(int(num1 / num2))

        return stack[0]
```

### Complexity

```text
time: O(n)
space: O(n)
```

---

# Monotonic Stacks

## Core idea

A monotonic stack keeps elements in increasing or decreasing order.

It is useful when a problem asks for:

```text
next greater
next smaller
previous greater
previous smaller
nearest greater
nearest smaller
first warmer day
first taller building
span until blocked
```

The stack usually stores unresolved candidates.

### For next greater problems

Use a decreasing stack.

When the current value is greater than the stack top, it answers the stack top.

```python
while stack and curr > stack[-1]:
    old = stack.pop()
    # curr is the next greater value for old
stack.append(curr)
```

### Values vs indices

Store values when the answer only needs the value.

Store indices when the answer needs distance, width, or position.

---

## 496. Next Greater Element I

### Key idea

Precompute the next greater element for every number in `nums2`.

Instead of asking:

```text
For this number, what greater number appears later?
```

Ask:

```text
When I see a new number, which previous smaller numbers does it answer?
```

### Template

```python
class Solution:
    def nextGreaterElement(self, nums1: List[int], nums2: List[int]) -> List[int]:
        next_greater = {}
        stack = []

        for x in nums2:
            while stack and x > stack[-1]:
                old = stack.pop()
                next_greater[old] = x

            stack.append(x)

        for x in stack:
            next_greater[x] = -1

        return [next_greater[x] for x in nums1]
```

### Complexity

```text
time: O(len(nums1) + len(nums2))
space: O(len(nums2))
```

---

## 739. Daily Temperatures

### Key idea

This is a next greater problem, but the answer is the distance to the next greater temperature.

So store indices, not just values.

The stack stores indices of days waiting for a warmer future day.

### Template

```python
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        ans = [0] * len(temperatures)
        stack = []

        for i, temp in enumerate(temperatures):
            while stack and temp > temperatures[stack[-1]]:
                prev_i = stack.pop()
                ans[prev_i] = i - prev_i

            stack.append(i)

        return ans
```

### Invariant

```text
stack contains unresolved indices
temperatures at those indices are decreasing from bottom to top
```

### Complexity

```text
time: O(n)
space: O(n)
```

---

## 901. Online Stock Span

### Problem interpretation

The span for today is the number of consecutive days ending today where the price was less than or equal to today's price.

Look backward from today and stop at the first price greater than today's price.

### Key idea

Store compressed blocks:

```python
(price, span)
```

If today's price is greater than or equal to a previous price, it absorbs that previous price's entire span.

### Template

```python
class StockSpanner:

    def __init__(self):
        self.stack = []

    def next(self, price: int) -> int:
        span = 1

        while self.stack and self.stack[-1][0] <= price:
            old_price, old_span = self.stack.pop()
            span += old_span

        self.stack.append((price, span))
        return span
```

### Mental model

```text
Today absorbs all previous consecutive blocks with price <= today.
The first greater price blocks the span.
```

### Complexity

```text
amortized time per next call: O(1)
worst-case time for one call: O(n)
space: O(n)
```

Each price is pushed once and popped once across all calls.

---

## 853. Car Fleet

### Key idea

A car can only catch cars in front of it.

So sort cars by position descending, from closest to target to farthest from target.

For each car, compute time to target:

```python
time = (target - position) / speed
```

If a car behind reaches the target sooner than or equal to the fleet ahead, it catches that fleet.

If its time is greater than the slowest fleet ahead, it starts a new fleet.

### Template

```python
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        cars = []

        for p, s in zip(position, speed):
            cars.append((p, (target - p) / s))

        cars.sort(reverse=True)

        fleets = 0
        slowest_time_ahead = 0

        for p, time in cars:
            if time > slowest_time_ahead:
                fleets += 1
                slowest_time_ahead = time

        return fleets
```

### Notes

Do not be afraid to sort when relative order matters and the input is unordered.

Here, sorting is necessary because fleets depend on who is ahead and who is behind.

### Complexity

```text
time: O(n log n)
space: O(n)
```

---

## 84. Largest Rectangle in Histogram

### Key idea

Think of each bar as the limiting height of a rectangle.

For a bar of height `h`, the widest rectangle using `h` as the minimum height extends:

```text
left until first shorter bar
right until first shorter bar
```

So when a current bar is shorter than the stack top, the current bar becomes the right boundary for the popped bar.

Use an increasing stack of indices.

### Boundary formula

When popping index `j`:

```python
height = heights[j]
right_boundary = i
left_boundary = stack[-1] if stack else -1
width = right_boundary - left_boundary - 1
area = height * width
```

Why `-1`?

If there is no smaller bar to the left, pretend the left wall is just before index `0`, at index `-1`.

Why subtract `1`?

The left and right boundaries are not included in the rectangle. The rectangle is the space between them.

### Template

```python
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        stack = []
        max_area = 0

        heights.append(0)

        for i, h in enumerate(heights):
            while stack and h < heights[stack[-1]]:
                j = stack.pop()
                height = heights[j]

                left_boundary = stack[-1] if stack else -1
                right_boundary = i
                width = right_boundary - left_boundary - 1

                max_area = max(max_area, height * width)

            stack.append(i)

        heights.pop()
        return max_area
```

### Invariant

```text
stack stores indices with increasing heights
```

### Mental model

```text
Daily Temperatures:
pop when current is bigger because current answers previous colder days.

Largest Rectangle:
pop when current is smaller because current gives the right boundary.
```

### Complexity

```text
time: O(n)
space: O(n)
```

---

# Stack Pattern Summary

## Normal stack

Use when the most recent item matters first.

Examples:

```text
valid parentheses
RPN evaluation
Min Stack
```

## Monotonic stack

Use when looking for the next/previous greater/smaller thing.

Examples:

```text
Next Greater Element
Daily Temperatures
Online Stock Span
Largest Rectangle in Histogram
```

## Sorting + stack-like reasoning

Sometimes the stack idea only works after sorting.

Example:

```text
Car Fleet
```

Sorting by position gives the correct processing order.

---

# Personal Takeaways

- For stack problems, ask: what needs to be remembered from the past?
- For monotonic stacks, ask: what elements are still unresolved?
- If the answer needs distance or width, store indices.
- If the answer only needs values, values may be enough.
- A `while` loop inside a `for` loop can still be `O(n)` if each item is pushed once and popped once.
- Do not be afraid to sort if relative order matters and the input is unordered.
