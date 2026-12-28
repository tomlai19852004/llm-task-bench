# Ling-3.2-flash and Ling-3.1-flash vs DeepSeek-V4.1-Flash

Run on Dec 28, 2026, 14:19 to 14:23 (UTC+8). All calls through OpenRouter. Draft only. Not published.

## Setup

- Models: `inclusionai/ling-3.2-flash`, `inclusionai/ling-3.1-flash`, `deepseek/deepseek-v4.1-flash-1214`. No substitutions. Every response reported the requested model.
- Same 15 tasks as Dec 24, 2 runs each: 30 rows per model, 90 total.
- Same harness, commit `f5ab752`, with full outputs and cache logging. A small wrapper only logged whether the API returned cache metadata.
- Settings: temperature 0, max_tokens 8000, reasoning effort low, non-streaming, 8 parallel workers, default OpenRouter routing.
- Spend cap: $1 including smoke tests.

## Results

| Metric | Ling-3.2-flash | Ling-3.1-flash | DeepSeek-V4.1-Flash |
|---|---|---|---|
| List price per 1M input / output | $0.30 / $0.90 | $0.40 / $1.20 | $0.02 / $0.10 |
| Pass, overall | 25/30 (83.3%) | 27/30 (90.0%) | 28/30 (93.3%) |
| Coding | 9/12 (75.0%) | 9/12 (75.0%) | 10/12 (83.3%) |
| Agent | 8/10 (80.0%) | 10/10 (100%) | 10/10 (100%) |
| Reasoning | 8/8 (100%) | 8/8 (100%) | 8/8 (100%) |
| Median latency per request | 4.19s | 5.00s | 2.02s |
| p90 latency per request | 32.69s | 47.03s | 5.79s |
| Median latency per task | 8.82s | 13.67s | 4.07s |
| p90 latency per task | 55.20s | 71.04s | 9.14s |
| Output tok/s (median) | 119.8 | 73.1 | 106.8 |
| Requests | 47 | 52 | 50 |
| Avg input tokens per request | 458.4 | 530.6 | 469.6 |
| Avg output tokens per request | 1,424.4 | 1,432.6 | 680.7 |
| Avg reasoning tokens per request | 1,297.3 | 1,261.3 | 589.0 |
| Avg input tokens per task | 718.1 | 919.8 | 782.7 |
| Avg output tokens per task | 2,231.6 | 2,483.1 | 1,134.5 |
| Cached input tokens, total | 0 (0.0%) | 7,424 (26.9%) | 7,808 (33.3%) |
| Uncached input tokens, total | 21,543 (100%) | 20,169 (73.1%) | 15,673 (66.7%) |
| Avg cached / uncached input per request | 0.0 / 458.4 | 142.8 / 387.9 | 156.2 / 313.5 |
| Cache write tokens | 0 | 0 | 0 |
| Cost per task | $0.002224 | $0.003268 | $0.000227 |
| Cost per pass | $0.002669 | $0.003632 | $0.000243 |
| $ per 1,000 passes | $2.67 | $3.63 | $0.24 |
| Total spend | $0.066717 | $0.098054 | $0.006809 |

Latency is end to end. The main latency and token averages are per request, as in the Dec 24 report. Task latency sums the requests in a task. Output tok/s is completion tokens divided by the whole request time, including the wait for the first token. Output tokens include reasoning tokens. Costs are actual OpenRouter charges. List prices are from the OpenRouter catalog on Dec 28.

## Take

DeepSeek-V4.1-Flash passed the most tasks, 28/30, and was the cheapest and fastest. Ling-3.1-flash passed 27/30 at 14.9x DeepSeek's cost per pass. Ling-3.2-flash passed 25/30 at 11.0x. The newer Ling model did not beat the older one here.

All three models passed every reasoning task. Eight of the ten failures were coding tasks where the model used all 8,000 tokens on reasoning and wrote no code.

## Failures

### Ling-3.2-flash: 5 failures

- `agent_order_tracking`, runs 1 and 2: called `lookup_customer` with the masked email `jan***@example.com` instead of `jane@example.com`, then asked the user for the full email.
- `code_eval_rpn`, run 1: hit the 8,000-token cap while reasoning and returned an empty answer.
- `code_parse_duration`, run 2: hit the 8,000-token cap while reasoning and returned an empty answer.
- `code_semver_sort`, run 2: hit the 8,000-token cap while reasoning and returned an empty answer.

### Ling-3.1-flash: 3 failures

- `code_semver_sort`, runs 1 and 2: hit the 8,000-token cap while reasoning and returned an empty answer.
- `code_parse_duration`, run 2: hit the 8,000-token cap while reasoning and returned an empty answer.

### DeepSeek-V4.1-Flash: 2 failures

- `code_parse_duration`, run 1: hit the 8,000-token cap while reasoning and returned an empty answer (Ionstream).
- `code_eval_rpn`, run 1: hit the 8,000-token cap while reasoning and returned an empty answer (Ionstream).

## Cutoffs, providers and errors

- `finish=length`: 8 requests, all coding tasks. Ling-3.2-flash 3, Ling-3.1-flash 3, DeepSeek-V4.1-Flash 2. Each used 8,000 reasoning tokens.
- Ling-3.2-flash provider: DeepInfra 47.
- Ling-3.1-flash provider: Ant Digital 52.
- DeepSeek-V4.1-Flash providers: Ionstream 11, InferenceNet 8, Sail Research 7, Together 6, Morph 5, Perplexity 4, PrimaLabs 4, and one each from Makora, ModelRun, Doubleword, Particle AI and DeepInfra.
- No request errors and no retries in the full run or the smoke tests.

## Output checks

- 90 unique model/task/run rows, 30 per model.
- All 90 rows store `final_text` in full. Four rows are longer than 1,500 characters; the longest is 1,739. The 8 empty ones are the token-cap failures.
- All 36 coding rows have `code`, matching the code extracted from `final_text`. The 28 non-empty coding outputs compile. The other 8 are the empty token-cap failures.
- All 149 requests have `cached_tokens` and `cache_write_tokens`. The API itself returned both fields on every request, so the zeros are reported values, not missing fields. Cache writes were 0 everywhere.

## DeepSeek compared with Dec 24, for context only

| DeepSeek-V4.1-Flash | Dec 24 | Dec 28 |
|---|---|---|
| Pass | 29/30 | 28/30 |
| Median latency | 1.02s | 2.02s |
| p90 latency | 5.1s | 5.79s |
| Output tok/s | 162 | 106.8 |
| Cached input | 31% | 33.3% |
| $ per 1,000 passes | $0.24 | $0.24 |
| Total spend | $0.007000 | $0.006809 |
| Token-cap cutoffs | 1 | 2 |

DeepSeek's cost stayed about the same, but median latency doubled. Its provider mix changed. On Dec 24: Morph 12, Relace 11, Perplexity 9, Sail Research 8, and 10 requests across five other providers. The fair comparison between the three models is today's run.

## Caveats

- Each model ran on different providers. OpenRouter chose them automatically. Provider speed, pricing, caching and quantization can affect the results.
- Ling-3.2-flash used a masked email on both order-tracking runs. The saved data cannot show whether the model or DeepInfra masked it. This failure may be provider-specific.
- All models got the same 8,000-token limit, but most failures came from hitting it. A higher limit could change the ranking.
- All models were sent reasoning effort low. OpenRouter lists supported effort levels for DeepSeek, but does not list them for either Ling model, so low effort may not mean the same thing across models. Both Ling models used about twice as many output tokens as DeepSeek.
- Small sample: 30 tasks per model. One task is 3.3 percentage points.
- Ling-3.3-flash was not tested.

## Spend

- Full run: $0.171580.
- Smoke tests, stored separately in `smoke.jsonl` and excluded from the results: $0.001863. All three passed.
- Combined: $0.173443, under the $1 cap.

## Files

- `results.jsonl`: raw full-run results.
- `results.jsonl.cachemeta.jsonl`: cache metadata returned by the API.
- `analysis.txt`: output of `analyze.py`.
- `details.json`: additional metrics.
- `run.log`: run log.
- `smoke.jsonl`: separate smoke tests.
