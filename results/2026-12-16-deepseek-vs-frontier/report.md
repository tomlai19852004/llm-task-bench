# DeepSeek-V4.1-Flash vs the field: pass rate, speed, cost per task

Run on Dec 16, 2026 (SGT). All calls through OpenRouter.

## First, what broke

I couldn't test GPT-6.3 Astra, Gemini, or Claude. Every OpenAI, Google and Anthropic model returned HTTP 403 on this OpenRouter account: "The request is prohibited due to a violation of provider Terms Of Service." Even a plain "Say hi" got blocked. Older and cheaper models from those labs failed too (gpt-5-nano, claude-haiku-5.5, gemini-3.5-flash). The box is in Singapore, which is a supported region, so this looks like an account or key setting, not the prompt.

Models I meant to run (exact OpenRouter IDs):
- `openai/gpt-6.3-astra`: $8 / $40 per 1M in/out. Blocked (403).
- `google/gemini-4-carbon` / `google/gemini-4-argon` / `~google/gemini-pro-latest`: $4 / $20. Blocked (403). Google no longer names a "Pro" model. Gemini 4 Carbon is the newest top tier, and the Pro-latest alias is priced the same.
- `anthropic/claude-fable-5.2`: $8 / $40. Blocked (403). Fable sits above Opus now. Anthropic calls Fable 5.2 its "most capable" model. `anthropic/claude-opus-5.5` ($4 / $20) was blocked too.

So I ran DeepSeek-V4.1-Flash against the strongest models I could reach. The harness is ready. When the 403 is fixed, the big three are one command away.

## Results

15 tasks, 2 runs each, so 30 tasks per model. Cost is the actual OpenRouter charge.

| Model | $/1M in / out | Pass | Coding | Agent | Reasoning | Median latency | p90 latency | Output tok/s | Avg tokens in / out per request (reasoning) | $ per 1k tasks | $ per 1k passes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **deepseek/deepseek-v4.1-flash-1214** | 0.15 / 0.60 | **28/30 (93%)** | 10/12 | 10/10 | 8/8 | 1.2s | 4.6s | **175** | 466 / 664 (604) | **$0.18** | **$0.19** |
| x-ai/grok-4.7 | 2 / 6 | 30/30 (100%) | 12/12 | 10/10 | 8/8 | 2.2s | 18.8s | 78 | 1515 / 606 (516) | $7.91 | $7.91 |
| qwen/qwen4-max | 1.425 / 4.275 | 30/30 (100%) | 12/12 | 10/10 | 8/8 | 3.1s | 15.4s | 51 | 412 / 389 (225) | $3.90 | $3.90 |
| z-ai/glm-5.4 | 1.40 / 4.40 | 30/30 (100%) | 12/12 | 10/10 | 8/8 | 1.1s | 1.6s | 78 | 322 / 138 (38) | $1.53 | $1.53 |
| moonshotai/kimi-k3.1-pro | 0.21 / 8.10 | 29/30 (97%) | 11/12 | 10/10 | 8/8 | 1.4s | 3.0s | 113 | 436 / 188 (97) | $3.83 | $3.96 |
| deepseek/deepseek-v4-pro | 0.725 / 1.516 | 23/30 (77%) | 8/12 | 10/10 | 5/8 | 3.8s | 60.0s | 91 | 576 / 1531 (1445) | $4.69 | $6.12 |

Latency is per request, end to end. An agent task takes 2 to 4 requests. Tokens/s is completion tokens over the whole request time, so it includes the wait for the first token.

## Headline

DeepSeek-V4.1-Flash passed 28 of 30 tasks for $0.0054 total. Grok 4.7 passed all 30 for $0.24. That makes Flash about 42x cheaper per passed task. It was also the fastest at output, at 175 tok/s.

Both of its misses were the same thing. On one coding task it spent the full 8,000-token budget thinking and never wrote the code. That happened 2 out of 2 times. On tool calling it was perfect: 10/10.

Second surprise: the bigger DeepSeek-V4-Pro did worse than Flash. It hit the token cap 6 times and scored 77%.

## Direct takes

- For agent and tool-calling work, Flash is good enough. Every model went 10/10 on the agent tasks, and Flash did it for pennies.
- Watch the thinking budget. Flash and V4-Pro can loop in reasoning and return nothing. Set a cap and retry on `finish_reason: length`.
- GLM-5.4 is the quiet winner on speed. 30/30, 1.1s median, 1.6s p90. It costs about 8x more than Flash per task, but it's still cheap.
- These tasks are too easy for the top models. Four of them hit 100%. To split the frontier I need harder tasks.

## Method

- 15 tasks, all checked automatically. No model grades another model.
  - 6 coding: write a Python function or class. It runs locally against hidden unit tests (duration parser, interval merge, LRU cache, word counts, RPN eval, semver sort).
  - 5 agent: OpenAI-style function tools, with tool results simulated locally over several turns. A task passes only if the model makes the right calls in the right order with the right arguments, and gets the right final answer. The tasks are an order lookup chain, price plus discount plus FX, booking the earliest common calendar slot, a doc search that needs a second hop, and recovering from a bad ticker error.
  - 4 reasoning/data: CSV revenue sum, digit-sum count, date math, a seating logic puzzle. Each has one exact answer, and the puzzle was checked by brute force.
- Same system prompt, user prompts, `temperature 0`, `max_tokens 8000` and `reasoning effort: low` for every model.
- 2 runs per task per model. 12 parallel workers. Non-streaming, so I have no time-to-first-token numbers.
- Cost comes from the `usage.cost` field in each OpenRouter response.
- Code and tasks are in the repository root: `tasks.py`, `harness.py`, `analyze.py`, `validate_tasks.py` (reference solutions that pass every test). Raw results for this run are in this folder as `results.jsonl`.

## Caveats

- Small sample: 30 tasks per model. A single miss moves the pass rate by 3 points.
- The stand-ins are not the models you asked for. No GPT, Gemini or Claude numbers here.
- The tasks are mostly easy. Five models scored 93% or higher.
- OpenRouter routing adds latency, and the provider varies by request. Flash was served by Relace (40 requests), Fireworks (8) and Inferact vLLM (2). Kimi was spread across 13 providers. Grok and Qwen came straight from xAI and Alibaba.
- Reasoning effort was set to "low" for everyone to keep cost down. Defaults or "high" could change the ranking.
- Some providers ignore `temperature`, so runs are not fully deterministic.
- No errors, timeouts or rate limits. One Qwen request needed one retry. Token-cap cutoffs: Flash 2, V4-Pro 6, the rest 0.

## Spend

Benchmark: $0.66. With smoke tests and probes: $0.72 total, read from the key's usage. The cap was $10.

## Next

- Fix the OpenRouter 403 for OpenAI, Google and Anthropic. Check the account's provider and privacy settings, or contact OpenRouter support. Then rerun: `python3 harness.py results_frontier.jsonl openai/gpt-6.3-astra,google/gemini-4-carbon,anthropic/claude-fable-5.2 2`. Estimated cost: about $2 to $4.
- Add 5 harder tasks so the top models stop tying at 100%.
