# Research Evidence

This repository contains the simulation code, experiment configurations, raw run logs, and analysis outputs behind the thesis. All saved runs are stored under `starter_code/runs/` and `sandbox_experiments/runs/`.

| Category | Contents | What it shows |
|---|---|---|
| Raw LLM inputs and outputs | `llm_requests.jsonl`, `llm_calls.jsonl`, `provider_transport.jsonl`, `requests.jsonl`, `decision_inputs.jsonl`, and sandbox `ledger.jsonl` | Exact prompts sent, model replies, errors, and timestamps |
| Market and account data | `prices.csv`, `orders.csv`, `trades.csv`, `agents_state.csv`, `cashflows.csv`, `events.csv`, and sandbox round records | Clearing prices, fills, cash/share balances, and settlement |
| Configurations and protocols | YAML/JSON configs, `protocol.json`, `manifest.json`, and persona setups | Experimental rules, seeds, and parameters used |
| Analyses and plots | Derived JSON/CSV summaries, readouts, interpretation notes, and figures in `visual_analysis/` | Computed metrics, comparisons, and thesis plots |
| Incomplete and retry runs | Interrupted pilots, rate-limited DeepSeek continuations, stopped forum runs, and seed-42 wealth correction attempts | Full run history, retries, and excluded cells |

[research_inventory.csv](research_inventory.csv) lists every entry in `starter_code/runs/` and `sandbox_experiments/runs/` along with file counts, sizes, and JSONL/CSV/figure counts.
