# Subscription value by effort and monthly tier

This applies subscription prices to the same **37 settings** and scores as the [API analysis](README.md). Scores combine nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks recorded through **December 23, 2026**, and 1.0 is the average setting.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

**Claude Opus 5.6 Low** leads all three tiers, at +0.170 for `$20`, +0.169 for `$100` and +0.171 for `$200`. **Claude Opus 5.6 Medium** is second at every tier. Third place goes to **Claude Opus 5.6 High** at `$20` and **GPT-6.3 Astra Medium** at the other two. All of these rely on plan allowances measured on other models, as explained below.

## Top three settings per tier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Tier | Rank | Setting | Effective cost | Score | Value |
| --- | ---: | --- | ---: | ---: | ---: |
| $20/mo | 1 ★ | Claude Opus 5.6 Low | $17.47 | 1.205 | +0.170 |
| $20/mo | 2 ★ | Claude Opus 5.6 Medium | $19.90 | 1.213 | +0.144 |
| $20/mo | 3 ★ | Claude Opus 5.6 High | $26.49 | 1.253 | +0.111 |
| $100/mo | 1 ★ | Claude Opus 5.6 Low | $17.96 | 1.205 | +0.169 |
| $100/mo | 2 ★ | Claude Opus 5.6 Medium | $20.46 | 1.213 | +0.146 |
| $100/mo | 3 ★ | GPT-6.3 Astra Medium | $15.77 | 1.127 | +0.122 |
| $200/mo | 1 ★ | Claude Opus 5.6 Low | $17.56 | 1.205 | +0.171 |
| $200/mo | 2 ★ | Claude Opus 5.6 Medium | $20.01 | 1.213 | +0.148 |
| $200/mo | 3 ★ | GPT-6.3 Astra Medium | $15.68 | 1.127 | +0.120 |

![Top ten settings by monthly plan](outputs/subscription_tier_comparison.png)

These ranks compare all models at each tier. If you’ve already picked a model, its [best effort](README.md#which-effort-is-best-for-each-model) is the same at every tier.

## How to interpret prices

Effective cost is the API cost of running all nine benchmarks divided by the plan’s subsidy multiple. This assumes full use of the allowance at the SemiAnalysis workload mix. Using less of the plan raises the effective cost. The calculation applies each subsidy once.

Each tier uses the API scores unchanged and fits its own line to the efficient settings at the new prices. Like the API line, it charges the same amount of score for every doubling of cost. The README [compares it with curves that bend](README.md#curve-fit). There are 9 efficient settings at `$20` and 12 at the other two tiers. Changing a subsidy in the [explorer](https://masonpetrosky.github.io/tokenomics/) recalculates prices, Pareto membership and value ranks.

Every tier leaves out the same [dominated settings](README.md#inputs-and-method), which are found at API prices. This matters at `$20` for Claude Haiku 5.5 Low and Medium. Only Muse Ember 1.1 beats them, and Haiku’s allowance there is more than five times as generous, so they would be efficient at `$2.39` and `$5.86`. Including them would rank Low 9th and reorder many settings below the top three. At `$100` and `$200`, only Haiku 5.5 Low would no longer be dominated, and including it wouldn’t reorder the others.

### SemiAnalysis subsidy multiples

The [subsidy workbook](data/subscription_subsidies.xlsx) expresses the API value of each monthly allowance as a multiple of the plan price.

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.6` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra, measured on Opus 5.5 |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.6` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra, measured on Sonnet 5.5 |
| **Google AI** | `Gemini 4 Neon` & `Gemini Helium` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.3 Astra` | **22.5×** (`$450`) | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Plus Work/Codex / Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.2 Sol` & `GPT-6.1 Terra` | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200, measured on Sol |
| **Muse Code** | `Muse Ember 1.1` | **8.1×** (`$121`) | **10.1×** (`$504`) | **10.1×** | High (`$15`) / Power (`$50`) / Maximum (`$200`, scaled from Power) |

- **Opus 5.6 and Sonnet 5.6** use the multiples measured on the 5.5 versions, which assumes the new models draw down the allowance at the same rate.
- **Fable 5.2** uses API pricing at the `$20` tier because Claude Pro doesn’t include it.
- **Gemini Helium** uses the Gemini 4 Neon multiples. SemiAnalysis’s December 18 estimates for Helium, [reported by FourWeekMBA](https://fourweekmba.com/ai-semianalysis-200-buys-72b-gemini-helium-tokens-5-5x-astra/), give almost the same values.
- **GPT-6.3 Astra** assumes three times the GPT-6.2 Astra allowance. For Astra on Plus in Work/Codex, the `$20` estimate scales Pro 100 by the GPT-6.2 Sol ratio (9.3 / 21.8) and applies the same increase.
- **Muse Ember 1.1** uses the Muse Wonder multiples, which date from before Ember 1.1 was released. The `$20` tier uses the Muse Code High plan at `$15` per month, and the `$100` tier uses the Power plan at `$50`. The `$200` tier uses the Maximum plan. [Meta’s limits](https://dev.meta.ai/products/muse-code) give it four times Power’s usage at four times the price, so it gets the same multiple.

## Results at $100 per month

![Subscription scores, effective prices and value ranking](outputs/subscription_score_vs_cost_ranking.png)

| Provider | Settings | Mean API value | Mean plan value | Median plan value | Best plan value |
| --- | ---: | ---: | ---: | ---: | ---: |
| OpenAI | 13 | -0.061 | -0.081 | -0.097 | +0.122 |
| Muse | 3 | +0.004 | -0.129 | -0.132 | -0.116 |
| Anthropic | 14 | -0.075 | -0.189 | -0.026 | +0.169 |
| Google | 7 | -0.306 | -0.440 | -0.418 | -0.396 |

## Full ranking at $100 per month

Δ is the number of places gained relative to API pricing. Value is the score minus the fitted score at the effective cost. ★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Δ | API cost | Subsidy | Setting | Effective cost | Score | Fitted score | Value |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | +0 | $1,028.85 | 57.3× | Claude Opus 5.6 Low | $17.96 | 1.205 | 1.036 | +0.169 |
| 2 ★ | +0 | $1,172.34 | 57.3× | Claude Opus 5.6 Medium | $20.46 | 1.213 | 1.067 | +0.146 |
| 3 ★ | +2 | $832.76 | 52.8× | GPT-6.3 Astra Medium | $15.77 | 1.127 | 1.005 | +0.122 |
| 4 ★ | -1 | $1,560.01 | 57.3× | Claude Opus 5.6 High | $27.23 | 1.253 | 1.135 | +0.118 |
| 5 ★ | +10 | $510.10 | 42.1× | Claude Sonnet 5.6 Medium | $12.12 | 0.984 | 0.942 | +0.042 |
| 6 | +3 | $1,689.81 | 52.8× | GPT-6.3 Astra High | $32.00 | 1.214 | 1.174 | +0.040 |
| 7 ★ | +0 | $2,408.29 | 57.3× | Claude Opus 5.6 xHigh | $42.03 | 1.274 | 1.239 | +0.035 |
| 8 ★ | +10 | $390.71 | 42.1× | Claude Sonnet 5.6 Low | $9.28 | 0.898 | 0.878 | +0.020 |
| 9 | +4 | $964.77 | 42.1× | Claude Sonnet 5.6 High | $22.92 | 1.107 | 1.094 | +0.013 |
| 10 | +6 | $2,495.83 | 52.8× | GPT-6.3 Astra xHigh | $47.27 | 1.244 | 1.267 | -0.023 |
| 11 | -5 | $324.08 | 21.8× | GPT-6.2 Sol Medium | $14.87 | 0.963 | 0.991 | -0.027 |
| 12 | -8 | $466.83 | 21.8× | GPT-6.2 Sol High | $21.41 | 1.032 | 1.078 | -0.046 |
| 13 ★ | +14 | $320.62 | 52.8× | GPT-6.3 Astra Low | $6.07 | 0.713 | 0.777 | -0.064 |
| 14 | +3 | $1,868.15 | 42.1× | Claude Sonnet 5.6 xHigh | $44.37 | 1.187 | 1.252 | -0.065 |
| 15 | -7 | $598.10 | 21.8× | GPT-6.2 Sol xHigh | $27.44 | 1.040 | 1.137 | -0.097 |
| 16 | +5 | $150.11 | 21.8× | GPT-6.2 Sol Low | $6.89 | 0.703 | 0.807 | -0.104 |
| 17 ★ | -5 | $50.24 | 10.1× | Muse Ember 1.1 High | $4.97 | 0.614 | 0.729 | -0.116 |
| 18 | -7 | $64.46 | 10.1× | Muse Ember 1.1 xHigh | $6.38 | 0.657 | 0.789 | -0.132 |
| 19 | -9 | $76.03 | 10.1× | Muse Ember 1.1 Max | $7.53 | 0.688 | 0.828 | -0.140 |
| 20 ★ | -1 | $7,832.92 | 57.3× | Claude Opus 5.6 Max | $136.70 | 1.378 | 1.521 | -0.143 |
| 21 | -7 | $1,014.37 | 21.8× | GPT-6.2 Sol Max | $46.53 | 1.109 | 1.263 | -0.155 |
| 22 ★ | -2 | $6,440.87 | 52.8× | GPT-6.3 Astra Max | $121.99 | 1.338 | 1.493 | -0.156 |
| 23 ★ | +6 | $62.58 | 21.8× | GPT-6.1 Terra Low | $2.87 | 0.425 | 0.598 | -0.173 |
| 24 | +1 | $148.52 | 21.8× | GPT-6.1 Terra Medium | $6.81 | 0.623 | 0.805 | -0.181 |
| 25 | -3 | $228.91 | 21.8× | GPT-6.1 Terra High | $10.50 | 0.715 | 0.908 | -0.193 |
| 26 | -3 | $4,988.97 | 42.1× | Claude Sonnet 5.6 Max | $118.50 | 1.230 | 1.487 | -0.257 |
| 27 | -1 | $3,592.51 | 26.1× | Gemini 4 Neon High | $137.64 | 1.126 | 1.522 | -0.396 |
| 28 | +2 | $1,710.99 | 26.1× | Gemini 4 Neon Medium | $65.56 | 0.948 | 1.345 | -0.397 |
| 29 | +8 | $168.62 | 26.1× | Gemini Helium Low | $6.46 | 0.377 | 0.792 | -0.415 |
| 30 | +5 | $660.51 | 26.1× | Gemini Helium Medium | $25.31 | 0.700 | 1.118 | -0.418 |
| 31 | +1 | $4,270.77 | 26.1× | Gemini Helium xHigh | $163.63 | 1.094 | 1.564 | -0.469 |
| 32 | +4 | $767.50 | 26.1× | Gemini 4 Neon Low | $29.41 | 0.675 | 1.154 | -0.479 |
| 33 | -2 | $7,699.75 | 26.1× | Gemini 4 Neon xHigh | $295.01 | 1.199 | 1.704 | -0.506 |
| 34 | -10 | $3,021.42 | 12.3× | Claude Fable 5.2 Medium | $245.64 | 1.136 | 1.661 | -0.524 |
| 35 | -7 | $7,220.02 | 12.3× | Claude Fable 5.2 High | $586.99 | 1.221 | 1.869 | -0.648 |
| 36 | -3 | $12,374.37 | 12.3× | Claude Fable 5.2 xHigh | $1,006.05 | 1.268 | 1.997 | -0.729 |
| 37 | -3 | $23,311.85 | 12.3× | Claude Fable 5.2 Max | $1,895.27 | 1.324 | 2.148 | -0.824 |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) contains full rankings for all three tiers, a comparison sheet and the underlying multipliers. The `Ranking` tab shows `$100` per month. `Ranking 20` and `Ranking 200` show the other plans.

Run `python run_all.py` after following the [setup instructions](README.md#reproduce) to regenerate the subscription workbook, charts and dashboard.
