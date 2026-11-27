# Market simulation experiments

This repository contains a call-auction market simulator with rule-based and language-model traders, along with the data and figures from the thesis experiments.

- [starter_code/](starter_code/) contains the simulator, configurations, tests, and research scripts.
- [sandbox_experiments/](sandbox_experiments/) contains the extended wealth and public-post experiments.
- [visual_analysis/](visual_analysis/) contains plotting scripts and figures.
- [RESEARCH_EVIDENCE.md](RESEARCH_EVIDENCE.md) describes the saved inputs, outputs, and analyses.

All saved experiment runs and analyses are stored under [starter_code/runs/](starter_code/runs/) and [sandbox_experiments/runs/](sandbox_experiments/runs/). This includes baselines, screens, model probes, pilots, and retries. See [research_inventory.csv](research_inventory.csv) for the complete list.

## Install

Run this command from the repository root.

~~~sh
python -m pip install -r starter_code/requirements.txt
~~~

## Key thesis experiment folders

| Experiment | Saved runs and analyses |
|---|---|
| Market rules and maker skew | [Market validation](starter_code/runs/20261104_154730_market_validation_fff53e3b/), [Background diversity replication](starter_code/runs/background_diversity_20261106/) |
| News and execution | [Rule controls](starter_code/runs/20261102_191203_news_rule_controls_ca64e844/), [Initial news](starter_code/runs/20261104_140638_initial_news_ee0f084f/), [Downside confirmation](starter_code/runs/20261104_161605_downside_confirmation_1be3841b/) |
| Information and reflection | [Quiet components](starter_code/runs/20261105_012335_quiet_components_5066abab/) |
| Shared-history branching | [Common-prefix study](starter_code/runs/20261105_041035_common_prefix_ca10f93d/) |
| Order caps and removal | [Fixed-book order influence](starter_code/runs/order_influence_20261107/), [Dynamic order tape](starter_code/runs/dynamic_order_tape_20261108/) |
| Six-LLM DeepSeek cohort | [Seed 30841](starter_code/runs/goedel_cohort_20261108/), [Seed 31991](starter_code/runs/goedel_seed2_finish25_20261109/), [Cohort analysis](starter_code/runs/goedel_cohort_analysis_20261108/), [Two-seed analysis](starter_code/runs/deepseek_completed_analysis_20261109/) |
| Equal and unequal wealth | [100-round campaign](sandbox_experiments/runs/wealth_live_12llm_100round_fast110/) |
| Public opinion posts | [Forum campaign](sandbox_experiments/runs/forum_heterogeneous_s42_s43_110rpm/) |

Besides the main folders above, `starter_code/runs/` and `sandbox_experiments/runs/` also include:

- Baseline rule runs and initial skew/background screens
- Model capability and behaviour probes
- Earlier news, sequential-market, and horizon pilots
- Interrupted runs and retry attempts
