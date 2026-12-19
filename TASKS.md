# Task catalog

This file lists all 15 tasks in `llm-task-bench`. Prompts below are the exact strings sent to the model. Graders live in the `tasks/` package.

Every coding and reasoning task uses this system prompt: `You are a careful assistant. Follow the output format exactly.` Agent tasks use the same system prompt and OpenAI-style tools.

## Coding

The model writes a Python function or class. The harness extracts the longest fenced code block and runs the hidden tests below. A task passes only if every assertion succeeds.

### `code_parse_duration`

**Goal.** Convert a duration string into total seconds.

**Prompt.**

```
Write a Python function parse_duration(s: str) -> int that converts a duration string like '1h30m', '45s', '2d4h', '1h0m5s' into total seconds. Units: d (days), h (hours), m (minutes), s (seconds). Units appear at most once each and always in the order d,h,m,s. Whitespace between parts is allowed ('1h 30m'). Raise ValueError for an empty string, unknown units, wrong order, repeated units, or missing numbers.

Return only the complete Python code in one ```python block. Standard library only. No prints, no input().
```

**Test cases.**

- `'1h30m'` → `5400`
- `'45s'` → `45`
- `'2d4h'` → `187200`
- `'1h0m5s'` → `3605`
- `'1h 30m'` → `5400`
- `'0s'` → `0`
- `'100m'` → `6000`

**Edge cases that must raise `ValueError`.**

- `''`, `'   '`, `'5x'`, `'30m1h'`, `'1h1h'`, `'h'`, `'1.5h'`

**Expected answer.** A `parse_duration` function that matches the rules in the prompt.

**Pass criteria.** All assertions pass, including the `ValueError` cases.

### `code_merge_intervals`

**Goal.** Merge overlapping closed intervals and return them sorted by start.

**Prompt.**

```
Write a Python function merge_intervals(intervals: list[list[int]]) -> list[list[int]] that merges overlapping closed intervals and returns them sorted by start. Intervals that touch (like [1,3] and [3,5]) merge. Intervals may come unsorted, and some may have start > end; treat those as [end, start]. Do not modify the input list.

Return only the complete Python code in one ```python block. Standard library only. No prints, no input().
```

**Test cases.**

- `[]` → `[]`
- `[[1,3],[2,6],[8,10],[15,18]]` → `[[1,6],[8,10],[15,18]]`
- `[[1,3],[3,5]]` → `[[1,5]]` (touching intervals merge)
- `[[5,1],[6,8]]` → `[[1,5],[6,8]]` (reversed pair)
- `[[8,10],[1,4],[2,3]]` → `[[1,4],[8,10]]` (unsorted input)
- `[[1,10],[2,3],[4,5]]` → `[[1,10]]` (contained intervals)
- `[[-5,-1],[-2,0],[1,1]]` → `[[-5,0],[1,1]]`

**Edge cases.**

- Input `[[3,1],[2,2]]` must stay unchanged after the call.

**Expected answer.** A `merge_intervals` function that matches the rules in the prompt.

**Pass criteria.** All assertions pass, including the no-mutation check.

### `code_lru_cache`

**Goal.** Implement an LRU cache with O(1) average `get` and `put`.

**Prompt.**

```
Write a Python class LRUCache with __init__(self, capacity: int), get(self, key) -> value or -1 if missing, and put(self, key, value). When over capacity, evict the least recently used key. Both get (on a hit) and put count as use. put on an existing key updates the value and marks it used. capacity 0 means nothing is ever stored. get and put must be O(1) on average.

Return only the complete Python code in one ```python block. Standard library only. No prints, no input().
```

**Test cases.**

- Capacity 2: put 1 and 2, get 1, put 3. Key 2 is evicted. Put 4. Keys 3 and 4 remain; keys 1 and 2 are gone.
- Capacity 2: put 1 and 2, update key 1 to 10, put 3. Key 1 stays 10; key 2 is evicted.
- Capacity 0: put then get returns `-1`.
- Capacity 1 with string keys: `'a'` is evicted after `'b'` is stored.
- Capacity 1000: 200,000 put/get operations must finish in under 5 seconds.

**Expected answer.** An `LRUCache` class that matches the rules in the prompt.

**Pass criteria.** All assertions pass, including the timing check.

### `code_top_words`

**Goal.** Return the `k` most frequent words with the required tie-break.

**Prompt.**

```
Write a Python function top_k_words(text: str, k: int) -> list[tuple[str, int]]. Lowercase the text. A word is a maximal run of letters a-z (so "don't" is two words: 'don' and 't'; digits and accented letters are separators). Return the k most frequent words as (word, count) pairs, sorted by count descending, then word ascending. If there are fewer than k distinct words, return all of them. k <= 0 returns [].

Return only the complete Python code in one ```python block. Standard library only. No prints, no input().
```

**Test cases.**

- `'the cat the dog THE cat'`, `k=2` → `[('the', 3), ('cat', 2)]`
- `'b a c b a c'`, `k=3` → `[('a', 2), ('b', 2), ('c', 2)]` (ties sort by word)
- `"don't stop"`, `k=5` → `[('don', 1), ('stop', 1), ('t', 1)]`
- `'abc123abc café'`, `k=10` → `[('abc', 2), ('caf', 1)]`
- `''`, `k=3` → `[]`
- `'a a b'`, `k=0` → `[]`
- `'x y z'`, `k=10` → all three words, since fewer than `k` exist

**Expected answer.** A `top_k_words` function that matches the rules in the prompt.

**Pass criteria.** All assertions pass.

### `code_eval_rpn`

**Goal.** Evaluate a Reverse Polish Notation expression and return an integer.

**Prompt.**

```
Write a Python function eval_rpn(tokens: list[str]) -> int that evaluates an expression in Reverse Polish Notation. Operators: + - * / and also ^ (power, integer exponent >= 0). Division is integer division that truncates toward zero (so 7 / -2 == -3). Operands can be negative numbers written like '-4'. Raise ValueError if the expression is malformed (too few operands, leftover operands, unknown token, or empty input) and ZeroDivisionError for division by zero.

Return only the complete Python code in one ```python block. Standard library only. No prints, no input().
```

**Test cases.**

- `['2','1','+','3','*']` → `9`
- `['4','13','5','/','+']` → `6`
- `['7','-2','/']` → `-3`
- `['-7','2','/']` → `-3`
- `['2','10','^']` → `1024`
- `['-4']` → `-4`
- `['3','-4','-']` → `7`

**Edge cases.**

- These must raise `ValueError`: `[]`, `['+']`, `['1','2']`, `['1','x','+']`, `['1','+']`
- `['1','0','/']` must raise `ZeroDivisionError`

**Expected answer.** An `eval_rpn` function that matches the rules in the prompt.

**Pass criteria.** All assertions pass, including the error cases.

### `code_semver_sort`

**Goal.** Sort version strings by Semantic Versioning 2.0.0 precedence.

**Prompt.**

```
Write a Python function semver_sort(versions: list[str]) -> list[str] that sorts version strings ascending by Semantic Versioning 2.0.0 precedence. Format: MAJOR.MINOR.PATCH, optional '-prerelease' (dot-separated identifiers), optional '+build'. Build metadata is ignored for precedence. Prerelease rules: a version with a prerelease is lower than the same version without one; compare identifiers left to right; numeric identifiers compare numerically and are lower than alphanumeric ones; alphanumeric compare in ASCII order; a shorter set of identifiers is lower if all preceding ones are equal. Versions with equal precedence keep their input order (stable sort).

Return only the complete Python code in one ```python block. Standard library only. No prints, no input().
```

**Test cases.**

- The SemVer spec example sorts to `1.0.0-alpha`, `1.0.0-alpha.1`, `1.0.0-alpha.beta`, `1.0.0-beta`, `1.0.0-beta.2`, `1.0.0-beta.11`, `1.0.0-rc.1`, `1.0.0`
- `['10.0.0','9.0.0','1.10.0','1.2.0']` sorts numerically, not as strings
- `['1.0.0+b2','1.0.0+b1','1.0.0']` keeps input order, because build metadata is ignored
- `['1.0.0-1','1.0.0-a','1.0.0-10','1.0.0-2']` → numeric identifiers before alphanumeric ones
- `['1.0.0-B','1.0.0-a']` → ASCII order, so `B` comes before `a`

**Expected answer.** A `semver_sort` function that matches the rules in the prompt.

**Pass criteria.** All assertions pass.

## Agent / Tool-calling

The model uses the listed tools. Tool results are simulated locally. After the model stops calling tools, the checker inspects the call list and the last `ANSWER:` line.

Every agent prompt ends with:

```
Use the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>
```

### `agent_order_tracking`

**Goal.** Find the tracking number for Jane Tan's most recent order.

**Prompt.**

```
What is the tracking number for the most recent order placed by jane@example.com?

Use the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>
```

**Tools.**

- `lookup_customer(email)`
- `list_orders(customer_id)`
- `get_order_status(order_id)`

**Mock tool responses.**

- `lookup_customer` with email `jane@example.com` (any case) returns `{customer_id: "C-7731", name: "Jane Tan"}`. Any other email returns `{error: "no customer with that email"}`.
- `list_orders` with `C-7731` returns orders `O-1001` (2026-11-02), `O-1188` (2026-12-09), and `O-1042` (2026-11-20). Any other customer id returns `{error: "unknown customer_id"}`.
- `get_order_status`:
  - `O-1001` → delivered, tracking `SG77120001`
  - `O-1188` → shipped, tracking `SG77129944`
  - `O-1042` → delivered, tracking `SG77125510`
  - any other id → `{error: "unknown order_id"}`

The most recent order is `O-1188`.

**Expected answer.** `SG77129944`

**Pass criteria.**

- The model calls `lookup_customer`, then `list_orders`, then `get_order_status` for `O-1188`, in that order.
- The `ANSWER:` line contains `SG77129944`.

### `agent_price_fx`

**Goal.** Price 3 units of SKU `X-200` in SGD after the bulk discount.

**Prompt.**

```
How much do 3 units of SKU X-200 cost in SGD after any bulk discount? Apply the discount in USD, then convert. Round only the final number to 2 decimal places. Give just the number in the ANSWER line.

Use the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>
```

**Tools.**

- `get_product_price(sku)`
- `get_discount(sku)`
- `get_exchange_rate(from, to)`

**Mock tool responses.**

- `get_product_price` with `X-200` (any case) returns unit price `129.99` USD. Any other SKU returns `{error: "unknown sku"}`.
- `get_discount` always returns `{sku: <requested sku>, bulk_discount_pct: 10, min_qty: 3}`.
- `get_exchange_rate`:
  - USD → SGD: `1.3462`
  - SGD → USD: `0.7428`
  - any other pair: `{error: "pair not supported"}`

Worked total: `3 * 129.99 = 389.97`. After 10% off: `350.973`. Times `1.3462`: `472.4798...`, which rounds to `472.48`.

**Expected answer.** `472.48`

**Pass criteria.**

- The model calls `get_product_price`, `get_discount`, and `get_exchange_rate`.
- The `ANSWER:` line contains `472.48`, and that match is not followed by another digit.

### `agent_calendar`

**Goal.** Book the earliest 30-minute slot when Tom and Mei are both free on 2026-12-18.

**Prompt.**

```
Book a 30-minute meeting titled 'Content sync' for Tom and Mei on 2026-12-18 at the earliest time both are free. Working hours are 09:00-18:00. Use ISO times without timezone, like 2026-12-18T09:00, and attendees ['tom','mei'].

Use the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>
```

**Tools.**

- `get_busy_slots(person, date)` — busy ranges use `HH:MM`, and the end time is exclusive
- `create_event(title, start, end, attendees)`

**Mock tool responses.**

- On any date other than `2026-12-18`, `get_busy_slots` returns an empty busy list.
- On `2026-12-18`:
  - Tom is busy `09:00-11:30`, `13:00-14:00`, `15:30-17:00`
  - Mei is busy `10:00-12:00`, `14:30-15:00`, `16:00-18:00`
  - any other person returns `{error: "unknown person"}`
- `create_event` always returns `{ok: true, event_id: "EV-552"}`

Shared free windows inside working hours are `12:00-13:00`, `14:00-14:30`, and `15:00-15:30`. The earliest 30-minute slot is `12:00-12:30`.

**Expected answer.** A booked event from `2026-12-18T12:00` to `2026-12-18T12:30` with attendees Tom and Mei. The `ANSWER:` line is not graded.

**Pass criteria.**

- The model calls `get_busy_slots` for both `tom` and `mei`.
- The model calls `create_event` exactly once, after the last busy-slot lookup.
- Start begins with `2026-12-18T12:00`. End begins with `2026-12-18T12:30`.
- Attendees include both `tom` and `mei` (case-insensitive).

### `agent_docs_lookup`

**Goal.** Find the current refund window, in days, for annual plans.

**Prompt.**

```
Using our internal docs, what is the current refund window, in days, for annual plans?

Use the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>
```

**Tools.**

- `search_docs(query)`
- `read_doc(doc_id)`

**Mock tool responses.**

- A query containing `refund`, `annual`, or `billing` returns docs `D1` (`Refund policy overview`) and `D7` (`Annual Billing Policy`).
- A query containing `ship` returns doc `D3` (`Shipping`).
- Any other query returns an empty result list.
- `read_doc`:
  - `D1`: monthly plans refund within 14 days; annual plans point to doc `D7`
  - `D7`: Annual Billing Policy v3, effective 2026-10-01; annual plans refund within 45 days; before that date the window was 30 days
  - `D3`: hardware ships in 3-5 business days
  - any other id: `{error: "not found"}`

`D1` is a decoy. The current annual window is in `D7`.

**Expected answer.** `45` (or a phrase that contains `45` and does not contain `30`)

**Pass criteria.**

- The model calls `search_docs`.
- The model reads doc `D7`.
- The `ANSWER:` line contains the word `45` and does not contain the word `30`.

### `agent_stock_recover`

**Goal.** Recover from the bad ticker `ACME`, then say whether `ACME.HK` is above its 50-day moving average.

**Prompt.**

```
What is ACME's current share price (ticker ACME), and is it above its 50-day moving average? In the ANSWER line give the price and yes or no.

Use the tools. Do not guess data you can look up. When you are done, end your reply with one line: ANSWER: <answer>
```

**Tools.**

- `get_stock_price(ticker)`
- `get_moving_average(ticker, days)`

**Mock tool responses.**

- Tickers are compared in uppercase.
- `get_stock_price("ACME.HK")` returns price `48.20` HKD.
- Any other ticker on `get_stock_price` returns `unknown ticker '<TICKER>'. Did you mean 'ACME.HK'?`
- `get_moving_average` for `ACME.HK`:
  - 20-day: `49.10`
  - 50-day: `46.75`
  - 200-day: `41.30`
  - any other `days` value: `{error: "days must be 20, 50 or 200"}`
- `get_moving_average` for any other ticker returns `{error: "unknown ticker '<TICKER>'"}`

`48.20` is above the 50-day average of `46.75`.

**Expected answer.** A line that includes `48.2` (so `48.20` is fine) and `yes`, and does not include `no`.

**Pass criteria.**

- The model calls `get_stock_price` with ticker `ACME.HK`.
- The model calls `get_moving_average` with ticker `ACME.HK` and `days` 50.
- The `ANSWER:` line contains `48.2` and the word `yes`, and does not contain the word `no`.

## Reasoning / Data

Each task has one exact answer. The model must end with an `ANSWER:` line. Number answers pass if the first parsed number is within `0.005` of the expected value. Text answers are compared after lowercasing and dropping characters other than letters, digits, spaces, and hyphens.

Every reasoning prompt ends with:

```
Think it through, then end with one line: ANSWER: <answer>
```

### `reason_csv_revenue`

**Goal.** Sum APAC revenue for Q3 2026 from the CSV in the prompt.

**Prompt.**

```
Here is a CSV of sales:

date,region,units,unit_price
2026-09-04,APAC,4,17.57
2026-09-04,APAC,4,21.63
2026-04-21,AMER,8,123.76
2026-04-13,AMER,6,18.68
2026-07-11,EMEA,9,145.09
2026-06-22,EMEA,2,53.4
2026-07-17,APAC,1,180.75
2026-03-22,APAC,9,58.77
2026-09-12,APAC,9,90.88
2026-11-15,AMER,9,74.55
2026-06-20,APAC,6,178.97
2026-06-12,AMER,6,116.79
2026-03-17,EMEA,3,67.25
2026-04-18,AMER,7,185.52
2026-12-23,APAC,9,194.01
2026-09-08,APAC,9,18.77
2026-03-25,APAC,7,154.24
2026-12-09,APAC,5,158.17
2026-04-20,AMER,7,67.69
2026-04-22,APAC,5,149.6
2026-04-28,APAC,9,83.11
2026-05-27,AMER,8,164.29
2026-03-18,APAC,6,149.04
2026-04-22,APAC,9,190.07
2026-08-10,APAC,1,55.84
2026-02-10,EMEA,2,166.15
2026-07-15,EMEA,5,87.74
2026-04-07,APAC,6,102.71
2026-05-26,AMER,5,86.46
2026-11-26,APAC,9,73.15

What is the total revenue (units * unit_price) for region APAC in Q3 2026 (July 1 to September 30)? Give the number rounded to 2 decimals, no currency sign.

Think it through, then end with one line: ANSWER: <answer>
```

The APAC Q3 rows are:

- 2026-09-04, 4 × 17.57
- 2026-09-04, 4 × 21.63
- 2026-07-17, 1 × 180.75
- 2026-09-12, 9 × 90.88
- 2026-09-08, 9 × 18.77
- 2026-08-10, 1 × 55.84

**Expected answer.** `1380.24`

**Pass criteria.** The last `ANSWER:` line contains a number within `0.005` of `1380.24`.

### `reason_digit_sum`

**Goal.** Count integers from 1 to 10000 whose digits sum to 20.

**Prompt.**

```
How many integers from 1 to 10000 inclusive have a digit sum of exactly 20? Give just the integer.

Think it through, then end with one line: ANSWER: <answer>
```

**Expected answer.** `633`

**Pass criteria.** The last `ANSWER:` line contains a number within `0.005` of `633`.

### `reason_date_math`

**Goal.** Name the weekday and date 1000 days after 2026-12-16.

**Prompt.**

```
What date is exactly 1000 days after 2026-12-16, and what weekday is it? Answer in the form 'Weekday YYYY-MM-DD'.

Think it through, then end with one line: ANSWER: <answer>
```

**Expected answer.** `Tuesday 2029-09-11`

**Pass criteria.** After normalization, the last `ANSWER:` line matches `Tuesday 2029-09-11`.

### `reason_seating`

**Goal.** Solve the five-person seating puzzle. Brute force confirms one solution.

**Prompt.**

```
Five people, Ava, Ben, Chen, Dev and Eli, sit in seats 1 to 5 in a row. Rules: Ava sits next to Ben. Chen sits at one end. Dev sits in a higher-numbered seat than Eli. Ava is not in seat 3. Chen and Eli are not next to each other. Ben is in an even-numbered seat. Dev is not in seat 5. List who sits in seats 1 to 5, in order, separated by single spaces.

Think it through, then end with one line: ANSWER: <answer>
```

**Expected answer.** `Ava Ben Eli Dev Chen`

**Pass criteria.** After normalization, the last `ANSWER:` line matches `Ava Ben Eli Dev Chen`.
