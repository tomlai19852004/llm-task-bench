"""Coding tasks. The model writes Python; hidden unit tests grade the result."""

CODE_SUFFIX = (
    "\n\nReturn only the complete Python code in one ```python block. "
    "Standard library only. No prints, no input()."
)

CODING = [
    dict(
        id="code_parse_duration",
        prompt=(
            "Write a Python function parse_duration(s: str) -> int that converts a duration string like '1h30m', '45s', '2d4h', '1h0m5s' into total seconds. Units: d (days), h (hours), m (minutes), s (seconds). Units appear at most once each and always in the order d,h,m,s. Whitespace between parts is allowed ('1h 30m'). Raise ValueError for an empty string, unknown units, wrong order, repeated units, or missing numbers."
            + CODE_SUFFIX
        ),
        tests="""
assert parse_duration('1h30m') == 5400
assert parse_duration('45s') == 45
assert parse_duration('2d4h') == 187200
assert parse_duration('1h0m5s') == 3605
assert parse_duration('1h 30m') == 5400
assert parse_duration('0s') == 0
assert parse_duration('100m') == 6000
for bad in ['', '5x', '30m1h', '1h1h', 'h', '1.5h', '   ']:
    try:
        parse_duration(bad)
        raise AssertionError('no error for ' + repr(bad))
    except ValueError:
        pass
""",
    ),
    dict(
        id="code_merge_intervals",
        prompt=(
            "Write a Python function merge_intervals(intervals: list[list[int]]) -> list[list[int]] that merges overlapping closed intervals and returns them sorted by start. Intervals that touch (like [1,3] and [3,5]) merge. Intervals may come unsorted, and some may have start > end; treat those as [end, start]. Do not modify the input list."
            + CODE_SUFFIX
        ),
        tests="""
assert merge_intervals([]) == []
assert merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]
assert merge_intervals([[1, 3], [3, 5]]) == [[1, 5]]
assert merge_intervals([[5, 1], [6, 8]]) == [[1, 5], [6, 8]]
assert merge_intervals([[8, 10], [1, 4], [2, 3]]) == [[1, 4], [8, 10]]
assert merge_intervals([[1, 10], [2, 3], [4, 5]]) == [[1, 10]]
original = [[3, 1], [2, 2]]
merge_intervals(original)
assert original == [[3, 1], [2, 2]]
assert merge_intervals([[-5, -1], [-2, 0], [1, 1]]) == [[-5, 0], [1, 1]]
""",
    ),
    dict(
        id="code_lru_cache",
        prompt=(
            "Write a Python class LRUCache with __init__(self, capacity: int), get(self, key) -> value or -1 if missing, and put(self, key, value). When over capacity, evict the least recently used key. Both get (on a hit) and put count as use. put on an existing key updates the value and marks it used. capacity 0 means nothing is ever stored. get and put must be O(1) on average."
            + CODE_SUFFIX
        ),
        tests="""
cache = LRUCache(2)
cache.put(1, 1)
cache.put(2, 2)
assert cache.get(1) == 1
cache.put(3, 3)
assert cache.get(2) == -1
cache.put(4, 4)
assert cache.get(1) == -1 and cache.get(3) == 3 and cache.get(4) == 4

cache = LRUCache(2)
cache.put(1, 1)
cache.put(2, 2)
cache.put(1, 10)
cache.put(3, 3)
assert cache.get(1) == 10 and cache.get(2) == -1

cache = LRUCache(0)
cache.put(1, 1)
assert cache.get(1) == -1

cache = LRUCache(1)
cache.put('a', 1)
cache.put('b', 2)
assert cache.get('a') == -1 and cache.get('b') == 2

import time
cache = LRUCache(1000)
started = time.time()
for i in range(200000):
    cache.put(i, i)
    cache.get(i - 500)
assert time.time() - started < 5
""",
    ),
    dict(
        id="code_top_words",
        prompt=(
            "Write a Python function top_k_words(text: str, k: int) -> list[tuple[str, int]]. Lowercase the text. A word is a maximal run of letters a-z (so \"don't\" is two words: 'don' and 't'; digits and accented letters are separators). Return the k most frequent words as (word, count) pairs, sorted by count descending, then word ascending. If there are fewer than k distinct words, return all of them. k <= 0 returns []."
            + CODE_SUFFIX
        ),
        tests="""
assert top_k_words('the cat the dog THE cat', 2) == [('the', 3), ('cat', 2)]
assert top_k_words('b a c b a c', 3) == [('a', 2), ('b', 2), ('c', 2)]
assert top_k_words("don't stop", 5) == [('don', 1), ('stop', 1), ('t', 1)]
assert top_k_words('abc123abc café', 10) == [('abc', 2), ('caf', 1)]
assert top_k_words('', 3) == []
assert top_k_words('a a b', 0) == []
assert top_k_words('x y z', 10) == [('x', 1), ('y', 1), ('z', 1)]
""",
    ),
    dict(
        id="code_eval_rpn",
        prompt=(
            "Write a Python function eval_rpn(tokens: list[str]) -> int that evaluates an expression in Reverse Polish Notation. Operators: + - * / and also ^ (power, integer exponent >= 0). Division is integer division that truncates toward zero (so 7 / -2 == -3). Operands can be negative numbers written like '-4'. Raise ValueError if the expression is malformed (too few operands, leftover operands, unknown token, or empty input) and ZeroDivisionError for division by zero."
            + CODE_SUFFIX
        ),
        tests="""
assert eval_rpn(['2', '1', '+', '3', '*']) == 9
assert eval_rpn(['4', '13', '5', '/', '+']) == 6
assert eval_rpn(['7', '-2', '/']) == -3
assert eval_rpn(['-7', '2', '/']) == -3
assert eval_rpn(['2', '10', '^']) == 1024
assert eval_rpn(['-4']) == -4
assert eval_rpn(['3', '-4', '-']) == 7
for bad in [[], ['+'], ['1', '2'], ['1', 'x', '+'], ['1', '+']]:
    try:
        eval_rpn(bad)
        raise AssertionError('no error ' + repr(bad))
    except ValueError:
        pass
try:
    eval_rpn(['1', '0', '/'])
    raise AssertionError('no zde')
except ZeroDivisionError:
    pass
""",
    ),
    dict(
        id="code_semver_sort",
        prompt=(
            "Write a Python function semver_sort(versions: list[str]) -> list[str] that sorts version strings ascending by Semantic Versioning 2.0.0 precedence. Format: MAJOR.MINOR.PATCH, optional '-prerelease' (dot-separated identifiers), optional '+build'. Build metadata is ignored for precedence. Prerelease rules: a version with a prerelease is lower than the same version without one; compare identifiers left to right; numeric identifiers compare numerically and are lower than alphanumeric ones; alphanumeric compare in ASCII order; a shorter set of identifiers is lower if all preceding ones are equal. Versions with equal precedence keep their input order (stable sort)."
            + CODE_SUFFIX
        ),
        tests="""
versions = [
    '1.0.0', '1.0.0-alpha', '1.0.0-alpha.1', '1.0.0-beta.11',
    '1.0.0-beta.2', '1.0.0-rc.1', '1.0.0-alpha.beta', '1.0.0-beta',
]
assert semver_sort(versions) == [
    '1.0.0-alpha', '1.0.0-alpha.1', '1.0.0-alpha.beta', '1.0.0-beta',
    '1.0.0-beta.2', '1.0.0-beta.11', '1.0.0-rc.1', '1.0.0',
]
assert semver_sort(['10.0.0', '9.0.0', '1.10.0', '1.2.0']) == ['1.2.0', '1.10.0', '9.0.0', '10.0.0']
assert semver_sort(['1.0.0+b2', '1.0.0+b1', '1.0.0']) == ['1.0.0+b2', '1.0.0+b1', '1.0.0']
assert semver_sort(['1.0.0-1', '1.0.0-a', '1.0.0-10', '1.0.0-2']) == ['1.0.0-1', '1.0.0-2', '1.0.0-10', '1.0.0-a']
assert semver_sort(['1.0.0-B', '1.0.0-a']) == ['1.0.0-B', '1.0.0-a']
""",
    ),
]

for task in CODING:
    task["category"] = "coding"
