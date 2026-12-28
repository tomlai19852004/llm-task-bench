# llm-task-bench

`llm-task-bench` is a lightweight benchmark of 15 auto-graded tasks: 6 coding, 5 multi-step agent/tool-calling, and 4 reasoning. It uses only the Python standard library. Every task is checked by a local grader. There is no LLM-as-judge.

**Read the full task catalog in [TASKS.md](TASKS.md).** It lists every prompt, test case, mock tool response, expected answer, and pass rule.

Author: [Tom Lai](https://tomlai.io) (`@tomlai_io`)

## Quickstart

Requires Python 3 and an [OpenRouter](https://openrouter.ai/) API key.

```bash
export OPENROUTER_API_KEY=your_key_here

# Confirm every grader accepts a known-good solution
python3 validate_tasks.py

# Run the suite. Usage: python3 harness.py <out.jsonl> <model1,model2,...> [runs] [task_ids]
python3 harness.py results.jsonl deepseek/deepseek-v4.1-flash-1214 2

# Summarize a results file
python3 analyze.py results.jsonl
```

`harness.py` reads `OPENROUTER_API_KEY` from the environment. Optional settings: `SPEND_CAP` (default `8.5`) and `WORKERS` (default `8`).

`analyze.py` takes a path to a JSONL results file. If you omit the path, it reads `results.jsonl` in the current directory. List prices in the summary table come from an optional local `models.json` dump of the OpenRouter models API. If that file is missing, the price column shows `n/a` and the rest of the report still prints.

## Tasks

The complete catalog, with exact prompts and pass criteria, is in [TASKS.md](TASKS.md). Task source lives in the `tasks/` package.

**Coding (6).** The model writes a Python function or class. The harness extracts the code and runs hidden unit tests.

- `code_parse_duration` — parse duration strings such as `1h30m` into seconds
- `code_merge_intervals` — merge overlapping closed intervals
- `code_lru_cache` — implement an LRU cache
- `code_top_words` — return the k most frequent words
- `code_eval_rpn` — evaluate reverse Polish notation
- `code_semver_sort` — sort Semantic Versioning 2.0.0 strings

**Agent / tool-calling (5).** The model uses OpenAI-style function tools. Tool results are simulated locally over several turns. A task passes only if the model makes the right calls, in the right order, with the right arguments, and gives the right final answer.

- `agent_order_tracking` — look up a customer, list orders, then fetch tracking
- `agent_price_fx` — apply a bulk discount, then convert USD to SGD
- `agent_calendar` — find the earliest shared free slot and book it
- `agent_docs_lookup` — search docs, then follow a second hop for the current policy
- `agent_stock_recover` — recover from a bad ticker and compare price to a moving average

**Reasoning / data (4).** Each task has one exact answer. The model must end with an `ANSWER:` line.

- `reason_csv_revenue` — sum APAC revenue for Q3 2026 from a CSV
- `reason_digit_sum` — count integers from 1 to 10000 whose digits sum to 20
- `reason_date_math` — name the weekday and date 1000 days after 2026-12-16
- `reason_seating` — solve a five-person seating puzzle with a unique solution

## Published run

The Dec 16, 2026 comparison of DeepSeek-V4.1-Flash against other reachable models is in [results/2026-12-16-deepseek-vs-frontier/report.md](results/2026-12-16-deepseek-vs-frontier/report.md). Raw JSONL for that run is in the same folder.
The Dec 24, 2026 rerun of the same 6 models with full outputs and cached token counts is in [results/2026-12-24-deepseek-vs-frontier/report.md](results/2026-12-24-deepseek-vs-frontier/report.md). Raw JSONL and `analysis.txt` are in the same folder.
The Dec 28, 2026 comparison of Ling-3.2-flash and Ling-3.1-flash against DeepSeek-V4.1-Flash is in [results/2026-12-28-ling-vs-deepseek/report.md](results/2026-12-28-ling-vs-deepseek/report.md). Raw JSONL and `analysis.txt` are in the same folder.

Each `results.jsonl` row stores the complete model response in `final_text` with no truncation. Coding rows also include `code`, the extracted Python passed to the grader, so the snippet can be run without re-parsing markdown fences. Failure `note` values keep the full grader message. Each request records `cached_tokens` and `cache_write_tokens` from OpenRouter `prompt_tokens_details`, so cached versus non-cached input is visible in `analyze.py`. The Dec 16 JSONL was written before these fields existed, so those rows still have truncated `final_text`/`note`, no `code` field, and missing cache token counts (treated as 0).

```bash
python3 analyze.py results/2026-12-16-deepseek-vs-frontier/results.jsonl
```

## License

MIT. See [LICENSE](LICENSE).
