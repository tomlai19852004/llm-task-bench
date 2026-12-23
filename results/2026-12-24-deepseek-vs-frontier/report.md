# Rerun: DeepSeek-V4.1-Flash vs the field, with full outputs

Run on Dec 24, 2026, 00:43 to 00:47 (UTC+8). All calls through OpenRouter. Harness at commit 51a26e8 (after PR #3). Draft only. Not published.

## What changed since Dec 16

Same 6 models, same 15 tasks, 2 runs each, same settings (`temperature 0`, `max_tokens 8000`, `reasoning effort: low`). The only harness change is logging:
- `final_text` is now the full response. Before, it kept the last 1,500 characters.
- Coding rows now have `code`, the exact Python the grader ran.
- Failure `note` values are kept in full.
- Each request now records `cached_tokens` and `cache_write_tokens`.

## Results

30 tasks per model. Cost is the actual OpenRouter charge.

| Model | $/1M in / out (list) | Pass | Coding | Agent | Reasoning | Median latency | p90 latency | Output tok/s | Avg in / out tok per request (reasoning) | Avg cached / uncached in tok (% cached) | $ per 1k tasks | $ per 1k passes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash-1214 | 0.02 / 0.10 | 29/30 (97%) | 11/12 | 10/10 | 8/8 | 1.0s | 5.1s | **162** | 469 / 527 (446) | 143 / 325 (31%) | **$0.23** | **$0.24** |
| moonshotai/kimi-k3.1-pro | 0.30 / 8.00 | **30/30 (100%)** | 12/12 | 10/10 | 8/8 | 1.2s | 3.6s | 102 | 437 / 243 (150) | 21 / 416 (5%) | $4.49 | $4.49 |
| qwen/qwen4-max | 1.425 / 4.275 | **30/30 (100%)** | 12/12 | 10/10 | 8/8 | 2.9s | 10.8s | 61 | 415 / 386 (207) | 49 / 366 (12%) | $3.77 | $3.77 |
| x-ai/grok-4.7 | 2 / 6 | **30/30 (100%)** | 12/12 | 10/10 | 8/8 | 2.1s | 23.7s | 71 | 1554 / 586 (497) | 1308 / 246 (84%) | $7.77 | $7.77 |
| z-ai/glm-5.4 | 1.40 / 4.40 | 26/30 (87%) | 11/12 | 8/10 | 7/8 | **0.8s** | **1.8s** | 99 | 319 / 133 (40) | 157 / 162 (49%) | $1.40 | $1.62 |
| deepseek/deepseek-v4-pro | 0.837 / 1.544 | 26/30 (87%) | 10/12 | 10/10 | 6/8 | 2.4s | 44.4s | 78 | 543 / 1303 (1197) | 60 / 483 (11%) | $4.65 | $5.37 |

Latency is per request, end to end. Tokens/s is completion tokens over the whole request time, so it includes the wait for the first token. List prices are from the OpenRouter models list on Dec 24.

## Headline

DeepSeek-V4.1-Flash passed 29 of 30 tasks for $0.007 total. Kimi, Qwen and Grok passed all 30. Grok cost $0.23, about 33x more than Flash.

Flash's one miss is the same bug as Dec 16. On `code_parse_duration` run 2 it spent all 8,000 tokens thinking and returned nothing.

GLM-5.4 was perfect on Dec 16. This time it missed 4.

## Direct takes

- Flash is still the value pick. It is the fastest at output and about 6x cheaper per task than GLM, the next cheapest.
- GLM's drop is mostly behavior, not luck. On `agent_stock_recover` it got the "unknown ticker, did you mean ACME.HK?" hint and refused to retry, because ACME.HK "may be a different company". On `agent_price_fx` it rounded to 472.50 instead of 472.48. It also failed `code_parse_duration` once and got the date math wrong once (2029-09-26, correct is 2029-09-11).
- DeepSeek-V4-Pro got better, 23/30 to 26/30, but it still thinks until it hits the cap. All 4 misses ended with `finish_reason: length` and an empty answer.
- Caching mostly shows up on multi-turn agent tasks. Grok is the outlier: 84% of its input was cached, on every task type. No provider reported cache writes.
- Three models tie at 100%. These tasks are still too easy to split the top.

## Cached vs uncached input

| Model | Avg cached | Avg uncached | % cached |
|---|---|---|---|
| deepseek/deepseek-v4.1-flash-1214 | 143 | 325 | 31% |
| z-ai/glm-5.4 | 157 | 162 | 49% |
| moonshotai/kimi-k3.1-pro | 21 | 416 | 5% |
| qwen/qwen4-max | 49 | 366 | 12% |
| x-ai/grok-4.7 | 1308 | 246 | 84% |
| deepseek/deepseek-v4-pro | 60 | 483 | 11% |

## Compared with Dec 16

| Model | Pass Dec 16 | Pass Dec 24 | Median latency Dec 16 -> Dec 24 | p90 Dec 16 -> Dec 24 | $ per 1k passes Dec 16 -> Dec 24 |
|---|---|---|---|---|---|
| deepseek/deepseek-v4.1-flash-1214 | 28/30 (93%) | 29/30 (97%) | 1.2s -> 1.0s | 4.6s -> 5.1s | $0.19 -> $0.24 |
| z-ai/glm-5.4 | 30/30 (100%) | 26/30 (87%) | 1.1s -> 0.8s | 1.6s -> 1.8s | $1.53 -> $1.62 |
| moonshotai/kimi-k3.1-pro | 29/30 (97%) | 30/30 (100%) | 1.4s -> 1.2s | 3.0s -> 3.6s | $3.96 -> $4.49 |
| qwen/qwen4-max | 30/30 (100%) | 30/30 (100%) | 3.1s -> 2.9s | 15.4s -> 10.8s | $3.90 -> $3.77 |
| x-ai/grok-4.7 | 30/30 (100%) | 30/30 (100%) | 2.2s -> 2.1s | 18.8s -> 23.7s | $7.91 -> $7.77 |
| deepseek/deepseek-v4-pro | 23/30 (77%) | 26/30 (87%) | 3.8s -> 2.4s | 60.0s -> 44.4s | $6.12 -> $5.37 |

- Agent tasks: 60/60 on Dec 16. 58/60 now, both misses from GLM.
- Token-cap cutoffs: Flash 2 -> 1, V4-Pro 6 -> 4, the rest 0.
- List prices moved. Flash dropped from 0.15 / 0.60 to 0.02 / 0.10 per 1M. But Flash's actual bill went up, from $0.0054 to $0.0070. The price it was charged did not follow the list price. V4-Pro list went up a bit (0.725 / 1.516 to 0.837 / 1.544). Kimi input went from 0.21 to 0.30.
- Providers changed. Flash was served by Relace for 40 of 50 requests on Dec 16. Now it was Morph 12, Relace 11, Perplexity 9, Sail Research 8, and others.

## Output checks

- 180 rows, 30 per model.
- 72 coding rows. 69 have runnable `code`, and every one compiles. The 3 empty ones had empty `final_text`: the model hit the 8,000-token cap while reasoning and wrote no code.
- Longest `final_text` is 2,331 characters. 8 rows are over 1,500, so the old cap would have cut them.
- All 302 requests have `cached_tokens` and `cache_write_tokens`. 109 had cached tokens above 0. Cache writes were 0 everywhere.

## Caveats

- Small sample: 30 tasks per model. One miss moves the pass rate by 3 points.
- No GPT, Gemini or Claude. Those were blocked with HTTP 403 on Dec 16 and were not retried.
- OpenRouter picks the provider per request, and providers changed between runs. Latency and price can move with them.
- Some providers ignore `temperature`, so repeat runs are not identical.
- No request errors, retries or rate limits.

## Spend

$0.6696, from the per-request `usage.cost`. The key's usage went from $0.7165 to $1.3860, a difference of $0.6696. The cap was $3.

## Files

`results.jsonl` (raw rows), `analysis.txt` (`analyze.py` output), `run.log`.
