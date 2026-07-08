# Arrays & Hashing — Problem Solving Notes

## Core Idea

Arrays & Hashing problems usually come down to choosing the right representation for fast lookup, grouping, counting, or prefix-style accumulation.

The main question is:

```text
What information do I need to access quickly?
```

Common answers:
- membership -> `set`
- counts -> `dict` / `Counter`
- grouping -> dictionary from key to list
- fixed alphabet counts -> length-26 array
- top frequencies -> heap or bucket list
- product/prefix info -> prefix/suffix running values

---

## Main Patterns

## 1. Hash Set for O(1) Membership

Use this when you need to repeatedly ask:

```text
Have I seen this value?
Does this value exist?
Can I check this neighbor quickly?
```

Example:

```python
nums_set = set(nums)
```

Then membership is average `O(1)`:

```python
if x in nums_set:
    ...
```

Mental rule:

```text
If I am repeatedly searching an array for values, consider a set.
```

---

## 2. Hash Map / Counter for Counts

Use this when you need frequencies.

```python
freq = defaultdict(int)

for x in nums:
    freq[x] += 1
```

or:

```python
freq = Counter(nums)
```

Mental rule:

```text
If the problem asks about frequency, duplicates, or counts, reach for a hash map.
```

---

## 3. Grouping by a Canonical Key

Use this when multiple different values should be considered equivalent.

Common for:
- Group Anagrams

The key should represent the important structure.

For anagrams, two common keys are:

### Sorted string key

```python
key = "".join(sorted(word))
```

### Character count key

```python
count = [0] * 26

for c in word:
    count[ord(c) - ord("a")] += 1

key = tuple(count)
```

The `ord` trick:

```python
ord(c) - ord("a")
```

converts a lowercase letter into an index from `0` to `25`.

Mental rule:

```text
To group equivalent things, create a key that is identical exactly when the things are equivalent.
```

---

## 4. Bucket List for Frequency Problems

Use this when frequencies are bounded by `n`.

Common for:
- Top K Frequent Elements

If an element appears `f` times, put it in:

```python
buckets[f]
```

Example:

```python
buckets = [[] for _ in range(len(nums) + 1)]
```

Then scan from highest frequency down.

Mental rule:

```text
If frequency ranges from 0 to n, a bucket array can replace a heap.
```

---

## 5. Length Prefix Encoding

Use this when you need to encode/decode strings without ambiguity.

Common for:
- Encode and Decode Strings

Do not rely on a delimiter alone because the delimiter could appear inside a string.

Instead encode each string as:

```text
length + separator + string
```

Example:

```text
4#lint4#code
```

During decode:
1. Read digits until `#`.
2. Convert those digits to a length.
3. Read exactly that many characters.

Important:

```text
The length can have multiple digits.
```

So decode cannot just read one character for the length.

Mental rule:

```text
Encode enough information so decode never has to guess.
```

---

## 6. Prefix/Suffix Products

Use this when each answer depends on everything before and after an index.

Common for:
- Product of Array Except Self

Naive idea:

```text
answer[i] = product of all elements except nums[i]
```

The optimized idea:

```text
answer[i] = product of everything before i * product of everything after i
```

You can use the output array as the prefix array first, then multiply in the suffix with one running variable.

Mental rule:

```text
Use ret as the prefix product array, then scan backward with one suffix variable.
```

---

## 7. One-Pass Validation with Seen Sets

Use this when checking whether repeated values violate constraints.

Common for:
- Valid Sudoku

Instead of collecting all positions first, validate as you scan.

Track:
- values already seen in each row
- values already seen in each column
- values already seen in each 3x3 box

For Sudoku boxes:

```python
box = (r // 3, c // 3)
```

Important distinction:

```text
// gives which block.
% gives position inside a block.
```

Mental rule:

```text
For validation problems, scan once and store what has already appeared in each constraint group.
```

---

## 8. Only Start at True Sequence Starts

Use this when finding consecutive sequences.

Common for:
- Longest Consecutive Sequence

The key insight:

```text
Only count upward from numbers that have no predecessor.
```

So for a number `x`, only start counting if:

```python
x - 1 not in nums_set
```

Then count:

```python
while x + length in nums_set:
    length += 1
```

Mental rule:

```text
Do not start counting in the middle of a sequence.
Only count once from the beginning.
```

---

# General Things Learned

## 1. Hashing often changes the problem from search to lookup

Without hashing, many problems become nested loops.

With hashing:

```text
Search through array -> O(n)
Check set/dict -> O(1) average
```

This often turns `O(n^2)` into `O(n)`.

---

## 2. The key design matters

For grouping problems, the key is the solution.

Examples:

```text
Anagrams -> character counts or sorted string
Sudoku box -> (r // 3, c // 3)
Frequency bucket -> count
Encode/decode -> length prefix
```

Mental rule:

```text
A good key captures exactly what makes two things equivalent or constrained.
```

---

## 3. Watch object types

Common Python details:
- Dictionary iteration gives keys.
- Use `.items()` for key/value pairs.
- Lists are mutable, so convert to tuples when using as dictionary keys.
- Strings are immutable, so building huge strings with repeated `+=` can be less efficient than appending to a list and joining.
- `ord(c) - ord("a")` maps lowercase letters to indices.

---

## 4. Output arrays can sometimes double as working arrays

For Product of Array Except Self, you do not need separate prefix and suffix arrays.

Use:

```text
ret = prefix products
right = running suffix product
```

Mental rule:

```text
If output already has the right shape, see if it can store intermediate state.
```

---

## 5. Be careful with delimiters

A delimiter-only encoding is ambiguous.

Example:

```text
["hello,world", "abc"]
```

If encoded using commas:

```text
hello,world,abc
```

decode cannot know where strings begin and end.

Mental rule:

```text
Delimiter alone is unsafe if strings can contain the delimiter.
Length prefix makes it unambiguous.
```

---

# Problem-by-Problem Breakdown

## 49. Group Anagrams

Core pattern:

```text
group by canonical key
```

Overarching idea:
- Anagrams have the same character counts.
- Use a dictionary from key to list of words.

Character count key:

```python
count = [0] * 26

for c in word:
    count[ord(c) - ord("a")] += 1

key = tuple(count)
groups[key].append(word)
```

Why `tuple(count)`?

```text
Lists are mutable and cannot be dictionary keys.
Tuples are immutable and can be dictionary keys.
```

Mental note:

```text
Use ord(c) - ord("a") to map letters to indices.
Anagrams share the same frequency vector.
```

---

## 347. Top K Frequent Elements

Core pattern:

```text
frequency count + bucket list
```

Overarching idea:
- Count how often each number appears.
- Since max frequency is at most `n`, create buckets by frequency.
- Scan buckets from high frequency to low frequency until you collect `k`.

Bucket setup:

```python
buckets = [[] for _ in range(len(nums) + 1)]
```

Fill:

```python
for num, count in freq.items():
    buckets[count].append(num)
```

Scan:

```python
for count in range(len(buckets) - 1, 0, -1):
    for num in buckets[count]:
        res.append(num)
        if len(res) == k:
            return res
```

Mental note:

```text
Bucket list gives O(n) time because frequencies are bounded by n.
```

Alternative:
- Heap solution is also valid: `O(n + m + k log m)`, where `m` is number of unique values.
- Bucket sort is the optimal `O(n)` approach.

---

## 271. Encode and Decode Strings

Core pattern:

```text
length prefix encoding
```

Overarching idea:
- Need to convert a list of strings into one string.
- Need to decode it exactly.
- Strings may contain separators, so a separator alone is not enough.

Encode each string as:

```text
len(s)#s
```

Example:

```text
4#lint4#code
```

Decode:
- Use pointer `i`.
- Move pointer `j` until `s[j] == "#"`.
- Length is `int(s[i:j])`.
- Actual string starts at `j + 1`.
- Read exactly `length` characters.

Important bug to avoid:

```text
Lengths can be 2+ digits.
Do not only read one digit.
```

Mental note:

```text
Use num + separator + string.
Decode reads digits until separator, then reads exact length.
```

---

## 238. Product of Array Except Self

Core pattern:

```text
prefix product + suffix product
```

Overarching idea:
- For each index, need product of all numbers except itself.
- This equals product before index times product after index.
- Avoid division.

Memory-optimized approach:
1. First pass: store prefix products in `ret`.
2. Second pass from right: multiply by running suffix product.

Mental structure:

```python
ret = [1] * len(nums)

prefix = 1
for i in range(len(nums)):
    ret[i] = prefix
    prefix *= nums[i]

suffix = 1
for i in range(len(nums) - 1, -1, -1):
    ret[i] *= suffix
    suffix *= nums[i]
```

Mental note:

```text
The ret array can be the only array.
First it stores products before i.
Then it gets multiplied by products after i.
```

Complexity:
- Time: `O(n)`
- Extra space ignoring output: `O(1)`

---

## 36. Valid Sudoku

Core pattern:

```text
one-pass validation with seen sets
```

Overarching idea:
- Each row, column, and 3x3 box cannot contain duplicate digits.
- Scan every cell once.
- If the value has already appeared in the current row, column, or box, return `False`.

Track:

```python
rows = defaultdict(set)
cols = defaultdict(set)
boxes = defaultdict(set)
```

For each non-empty cell:

```python
box = (r // 3, c // 3)

if val in rows[r] or val in cols[c] or val in boxes[box]:
    return False
```

Then add it to all three sets.

Mental note:

```text
Can be done in one pass.
Do not need to collect all positions first.
```

Important:

```text
r // 3 and c // 3 identify which 3x3 box the cell is in.
```

---

## 128. Longest Consecutive Sequence

Core pattern:

```text
set membership + only start at sequence starts
```

Overarching idea:
- Need longest run of consecutive integers.
- Use a set for `O(1)` average membership.
- Only begin counting at a number if it has no predecessor.

Start condition:

```python
if num - 1 not in nums_set:
```

Then count upward:

```python
length = 1

while num + length in nums_set:
    length += 1
```

Why this is `O(n)`:
- Each sequence is counted only from its smallest element.
- Numbers in the middle are not used as starts.

Mental note:

```text
Use set for O(1) access.
Only check from true starts, so each sequence is counted once.
```

---

# Quick Pattern Table

| Problem | Pattern | Key Idea |
|---|---|---|
| Group Anagrams | Canonical key | Same character count means same group |
| Top K Frequent | Bucket list | Frequency is bounded by n |
| Encode/Decode Strings | Length prefix | Decode should never guess |
| Product Except Self | Prefix/suffix | Output array can store prefix products |
| Valid Sudoku | Seen sets | Validate row, col, box in one pass |
| Longest Consecutive | Set starts | Only count from numbers with no predecessor |

---

# Arrays & Hashing Checklist

Before coding, ask:

```text
1. Do I need fast membership? -> set
2. Do I need counts? -> dict / Counter
3. Do I need grouping? -> design a canonical key
4. Are values bounded by n? -> consider bucket list
5. Does output depend on left and right sides? -> prefix/suffix
6. Can I validate in one pass using seen sets?
7. Am I accidentally using an ambiguous delimiter?
8. Am I checking every element too many times?
9. Can I start only from true starts?
10. Can the output array store intermediate state?
```

Core trigger summary:

```text
Anagrams -> character count key
Top K Frequent -> frequency buckets
Encode/Decode -> length prefix
Product Except Self -> prefix and suffix products
Valid Sudoku -> seen sets by row/col/box
Longest Consecutive -> set + only sequence starts
```
