# Subscription value by effort and monthly tier

This applies subscription prices to the same **49 settings** and scores as the [API analysis](README.md). Scores combine nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks recorded through **December 23, 2026**, and 1.0 is the average setting.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

**Claude Opus 5.6 Low** leads all three tiers, at +0.234 for `$20`, +0.185 for `$100` and +0.186 for `$200`. **Claude Opus 5.6 Medium** is second at every tier. Third place goes to **Claude Opus 5.6 High** at `$20` and **GPT-6.3 Astra Medium** at the other two. All of these rely on plan allowances measured on other models, as explained below.

## Top three settings per tier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Tier | Rank | Setting | Effective cost | Score | Value |
| --- | ---: | --- | ---: | ---: | ---: |
| $20/mo | 1 ★ | Claude Opus 5.6 Low | $17.47 | 1.291 | +0.234 |
| $20/mo | 2 ★ | Claude Opus 5.6 Medium | $19.90 | 1.298 | +0.196 |
| $20/mo | 3 ★ | Claude Opus 5.6 High | $26.49 | 1.343 | +0.140 |
| $100/mo | 1 ★ | Claude Opus 5.6 Low | $17.96 | 1.291 | +0.185 |
| $100/mo | 2 ★ | Claude Opus 5.6 Medium | $20.46 | 1.298 | +0.158 |
| $100/mo | 3 ★ | GPT-6.3 Astra Medium | $15.77 | 1.208 | +0.136 |
| $200/mo | 1 ★ | Claude Opus 5.6 Low | $17.56 | 1.291 | +0.186 |
| $200/mo | 2 ★ | Claude Opus 5.6 Medium | $20.01 | 1.298 | +0.160 |
| $200/mo | 3 ★ | GPT-6.3 Astra Medium | $15.68 | 1.208 | +0.133 |

![Top ten settings by monthly plan](outputs/subscription_tier_comparison.png)

These ranks compare all models at each tier. If you’ve already picked a model, its [best effort](README.md#which-effort-is-best-for-each-model) is the same at every tier.

## How to interpret prices

Effective cost is the API cost of running all nine benchmarks divided by the plan’s subsidy multiple. This assumes full use of the allowance at the SemiAnalysis workload mix. Using less of the plan raises the effective cost. The calculation applies each subsidy once.

Each tier uses the API scores unchanged and fits its own line to the efficient settings at the new prices. Like the API line, it charges the same amount of score for every doubling of cost. The README [compares it with curves that bend](README.md#curve-fit). There are 12 efficient settings at each tier. Changing a subsidy in the [explorer](https://masonpetrosky.github.io/tokenomics/) recalculates prices, Pareto membership and value ranks.

### SemiAnalysis subsidy multiples

The [subsidy workbook](data/subscription_subsidies.xlsx) expresses the API value of each monthly allowance as a multiple of the plan price.

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.6` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra, measured on Opus 5.5 |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.6` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra, measured on Sonnet 5.5 |
| **Anthropic** | `Claude Haiku 5.5` | **46.7×** (`$934`) | **38.4×** (`$3.8K`) | **38.4×** | Pro / Max, with Max also used for Ultra |
| **Google AI** | `Gemini 4 Neon` & `Gemini Helium` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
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
| OpenAI | 15 | -0.064 | -0.114 | -0.111 | +0.136 |
| Muse | 3 | +0.023 | -0.147 | -0.148 | -0.131 |
| Anthropic | 20 | -0.202 | -0.306 | -0.320 | +0.185 |
| Google | 11 | -0.352 | -0.616 | -0.514 | -0.431 |

## Full ranking at $100 per month

Δ is the number of places gained relative to API pricing. Value is the score minus the fitted score at the effective cost. ★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Δ | API cost | Subsidy | Setting | Effective cost | Score | Fitted score | Value |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | +0 | $1,028.85 | 57.3× | Claude Opus 5.6 Low | $17.96 | 1.291 | 1.106 | +0.185 |
| 2 ★ | +0 | $1,172.34 | 57.3× | Claude Opus 5.6 Medium | $20.46 | 1.298 | 1.140 | +0.158 |
| 3 ★ | +2 | $832.76 | 52.8× | GPT-6.3 Astra Medium | $15.77 | 1.208 | 1.072 | +0.136 |
| 4 ★ | -1 | $1,560.01 | 57.3× | Claude Opus 5.6 High | $27.23 | 1.343 | 1.214 | +0.128 |
| 5 | +3 | $1,689.81 | 52.8× | GPT-6.3 Astra High | $32.00 | 1.300 | 1.256 | +0.044 |
| 6 ★ | +9 | $510.10 | 42.1× | Claude Sonnet 5.6 Medium | $12.12 | 1.047 | 1.004 | +0.043 |
| 7 ★ | +2 | $2,408.29 | 57.3× | Claude Opus 5.6 xHigh | $42.03 | 1.365 | 1.327 | +0.038 |
| 8 ★ | +10 | $390.71 | 42.1× | Claude Sonnet 5.6 Low | $9.28 | 0.955 | 0.935 | +0.021 |
| 9 | +4 | $964.77 | 42.1× | Claude Sonnet 5.6 High | $22.92 | 1.182 | 1.169 | +0.012 |
| 10 | +6 | $2,495.83 | 52.8× | GPT-6.3 Astra xHigh | $47.27 | 1.334 | 1.358 | -0.024 |
| 11 | -5 | $324.08 | 21.8× | GPT-6.2 Sol Medium | $14.87 | 1.028 | 1.057 | -0.029 |
| 12 | -8 | $466.83 | 21.8× | GPT-6.2 Sol High | $21.41 | 1.103 | 1.152 | -0.049 |
| 13 ★ | +15 | $320.62 | 52.8× | GPT-6.3 Astra Low | $6.07 | 0.759 | 0.824 | -0.065 |
| 14 | +3 | $1,868.15 | 42.1× | Claude Sonnet 5.6 xHigh | $44.37 | 1.269 | 1.341 | -0.072 |
| 15 | -8 | $598.10 | 21.8× | GPT-6.2 Sol xHigh | $27.44 | 1.111 | 1.216 | -0.105 |
| 16 | +3 | $150.11 | 21.8× | GPT-6.2 Sol Low | $6.89 | 0.746 | 0.857 | -0.111 |
| 17 ★ | -5 | $50.24 | 10.1× | Muse Ember 1.1 High | $4.97 | 0.642 | 0.773 | -0.131 |
| 18 | -7 | $64.46 | 10.1× | Muse Ember 1.1 xHigh | $6.38 | 0.689 | 0.837 | -0.148 |
| 19 ★ | +1 | $7,832.92 | 57.3× | Claude Opus 5.6 Max | $136.70 | 1.478 | 1.634 | -0.156 |
| 20 | -10 | $76.03 | 10.1× | Muse Ember 1.1 Max | $7.53 | 0.720 | 0.880 | -0.160 |
| 21 | -7 | $1,014.37 | 21.8× | GPT-6.2 Sol Max | $46.53 | 1.186 | 1.354 | -0.168 |
| 22 ★ | -1 | $6,440.87 | 52.8× | GPT-6.3 Astra Max | $121.99 | 1.435 | 1.604 | -0.169 |
| 23 ★ | +7 | $62.58 | 21.8× | GPT-6.1 Terra Low | $2.87 | 0.442 | 0.630 | -0.188 |
| 24 | +2 | $148.52 | 21.8× | GPT-6.1 Terra Medium | $6.81 | 0.658 | 0.854 | -0.197 |
| 25 | -3 | $228.91 | 21.8× | GPT-6.1 Terra High | $10.50 | 0.757 | 0.967 | -0.210 |
| 26 | -3 | $356.49 | 21.8× | GPT-6.1 Terra xHigh | $16.35 | 0.837 | 1.082 | -0.245 |
| 27 | -2 | $4,988.97 | 42.1× | Claude Sonnet 5.6 Max | $118.50 | 1.316 | 1.596 | -0.281 |
| 28 | -4 | $930.05 | 21.8× | GPT-6.1 Terra Max | $42.66 | 1.003 | 1.331 | -0.328 |
| 29 | +15 | $111.50 | 38.4× | Claude Haiku 5.5 Low | $2.90 | 0.274 | 0.633 | -0.359 |
| 30 | -1 | $3,592.51 | 26.1× | Gemini 4 Neon High | $137.64 | 1.204 | 1.635 | -0.431 |
| 31 | +2 | $1,710.99 | 26.1× | Gemini 4 Neon Medium | $65.56 | 1.011 | 1.443 | -0.432 |
| 32 | +3 | $1,685.03 | 26.1× | Gemini Helium High | $64.56 | 0.998 | 1.439 | -0.441 |
| 33 | +10 | $168.62 | 26.1× | Gemini Helium Low | $6.46 | 0.386 | 0.840 | -0.455 |
| 34 | +5 | $660.51 | 26.1× | Gemini Helium Medium | $25.31 | 0.735 | 1.195 | -0.460 |
| 35 | +11 | $273.45 | 38.4× | Claude Haiku 5.5 Medium | $7.12 | 0.379 | 0.866 | -0.487 |
| 36 | +0 | $4,270.77 | 26.1× | Gemini Helium xHigh | $163.63 | 1.166 | 1.680 | -0.514 |
| 37 | +4 | $767.50 | 26.1× | Gemini 4 Neon Low | $29.41 | 0.713 | 1.234 | -0.521 |
| 38 | -4 | $7,699.75 | 26.1× | Gemini 4 Neon xHigh | $295.01 | 1.283 | 1.833 | -0.551 |
| 39 | +10 | $500.97 | 38.4× | Claude Haiku 5.5 High | $13.05 | 0.467 | 1.023 | -0.556 |
| 40 | +7 | $814.24 | 38.4× | Claude Haiku 5.5 xHigh | $21.20 | 0.581 | 1.149 | -0.568 |
| 41 | -14 | $3,021.42 | 12.3× | Claude Fable 5.2 Medium | $245.64 | 1.215 | 1.786 | -0.571 |
| 42 | -11 | $2,470.15 | 12.3× | Claude Fable 5.2 Low | $200.83 | 1.110 | 1.733 | -0.624 |
| 43 | +5 | $1,437.25 | 38.4× | Claude Haiku 5.5 Max | $37.43 | 0.664 | 1.297 | -0.633 |
| 44 | -12 | $7,220.02 | 12.3× | Claude Fable 5.2 High | $586.99 | 1.307 | 2.012 | -0.705 |
| 45 | -8 | $12,374.37 | 12.3× | Claude Fable 5.2 xHigh | $1,006.05 | 1.357 | 2.152 | -0.795 |
| 46 | -8 | $23,311.85 | 12.3× | Claude Fable 5.2 Max | $1,895.27 | 1.419 | 2.317 | -0.898 |
| 47 | -7 | $5,544.52 | 8.7× | Gemini 4 Carbon Medium | $637.30 | 1.107 | 2.034 | -0.926 |
| 48 | -6 | $7,843.67 | 8.7× | Gemini 4 Carbon High | $901.57 | 1.121 | 2.124 | -1.003 |
| 49 | -4 | $5,782.72 | 8.7× | Gemini 4 Carbon Low | $664.68 | 1.003 | 2.045 | -1.042 |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) contains full rankings for all three tiers, a comparison sheet and the underlying multipliers. The `Ranking` tab shows `$100` per month. `Ranking 20` and `Ranking 200` show the other plans.

Run `python run_all.py` after following the [setup instructions](README.md#reproduce) to regenerate the subscription workbook, charts and dashboard.
