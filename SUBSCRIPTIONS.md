# Subscription value by effort and monthly tier

This applies subscription prices to the same **51 settings** and scores as the [API analysis](README.md). Scores combine nine [Artificial Analysis](https://artificialanalysis.ai/evaluations) benchmarks recorded on **December 21, 2026**, and 1.0 is the average setting.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

**Claude Sonnet 5.6 Low** leads the `$20` tier at +0.125. **Claude Opus 5.6 Low** leads the `$100` and `$200` tiers at +0.057 and +0.060. Both rely on plan allowances that SemiAnalysis measured on Opus 5.5 and Sonnet 5.5, as explained below.

## Top three settings per tier

★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Tier | Rank | Setting | Effective cost | Score | Value |
| --- | ---: | --- | ---: | ---: | ---: |
| $20/mo | 1 ★ | Claude Sonnet 5.6 Low | $9.32 | 1.006 | +0.125 |
| $20/mo | 2 ★ | Claude Haiku 5.5 Low | $2.39 | 0.285 | +0.095 |
| $20/mo | 3 ★ | Claude Opus 5.6 Max | $133.16 | 1.550 | +0.093 |
| $100/mo | 1 ★ | Claude Opus 5.6 Low | $17.96 | 1.362 | +0.057 |
| $100/mo | 2 ★ | Claude Opus 5.6 Medium | $20.46 | 1.370 | +0.027 |
| $100/mo | 3 ★ | GPT-6.1 Terra Low | $2.87 | 0.463 | +0.021 |
| $200/mo | 1 ★ | Claude Opus 5.6 Low | $17.56 | 1.362 | +0.060 |
| $200/mo | 2 ★ | Claude Opus 5.6 Medium | $20.01 | 1.370 | +0.029 |
| $200/mo | 3 ★ | GPT-6.1 Terra Low | $2.79 | 0.463 | +0.024 |

![Top ten settings by monthly plan](outputs/subscription_tier_comparison.png)

## How to interpret prices

Effective cost is the API cost of running all nine benchmarks divided by the plan’s subsidy multiple. This assumes full use of the allowance at the SemiAnalysis workload mix. Using less of the plan raises the effective cost. The calculation applies each subsidy once.

Each tier uses the API scores unchanged and refits its own curve to the efficient settings at the new prices. There are 12 efficient settings at `$20`, 13 at `$100` and 13 at `$200`. Changing a subsidy in the [explorer](https://masonpetrosky.github.io/tokenomics/) recalculates prices, Pareto membership and value ranks.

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
| **OpenAI** | `GPT-6.2 Sol`, `GPT-6.1 Terra` & `GPT-6 Luna` | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200, measured on Sol |

- **Opus 5.6 and Sonnet 5.6** use the multiples measured on the 5.5 versions, which assumes the new models draw down the allowance at the same rate.
- **Fable 5.2** uses API pricing at the `$20` tier because Claude Pro doesn’t include it.
- **Gemini Helium** uses the Gemini 4 Neon multiples. SemiAnalysis’s December 18 estimates for Helium, [reported by FourWeekMBA](https://fourweekmba.com/ai-semianalysis-200-buys-72b-gemini-helium-tokens-5-5x-astra/), give almost the same values.
- **GPT-6.3 Astra** assumes three times the GPT-6.2 Astra allowance. For Astra on Plus in Work/Codex, the `$20` estimate scales Pro 100 by the GPT-6.2 Sol ratio (9.3 / 21.8) and applies the same increase.

## Results at $100 per month

![Subscription scores, effective prices and value ranking](outputs/subscription_score_vs_cost_ranking.png)

| Provider | Settings | Mean API value | Mean plan value | Median plan value | Best plan value |
| --- | ---: | ---: | ---: | ---: | ---: |
| OpenAI | 20 | -0.061 | -0.162 | -0.144 | +0.021 |
| Anthropic | 20 | -0.203 | -0.214 | -0.133 | +0.057 |
| Google | 11 | -0.359 | -0.425 | -0.434 | -0.200 |

## Full ranking at $100 per month

Δ is the number of places gained relative to API pricing. Value is the score minus the fitted score at the effective cost. ★ marks a Pareto-efficient setting. All ranks and differences use full precision before rounding for display.

| Rank | Δ | API cost | Subsidy | Setting | Effective cost | Score | Fitted score | Value |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | +3 | $1,028.85 | 57.3× | Claude Opus 5.6 Low | $17.96 | 1.362 | 1.304 | +0.057 |
| 2 ★ | +4 | $1,172.34 | 57.3× | Claude Opus 5.6 Medium | $20.46 | 1.370 | 1.342 | +0.027 |
| 3 ★ | +2 | $62.58 | 21.8× | GPT-6.1 Terra Low | $2.87 | 0.463 | 0.442 | +0.021 |
| 4 ★ | +5 | $832.76 | 52.8× | GPT-6.3 Astra Medium | $15.77 | 1.275 | 1.261 | +0.014 |
| 5 ★ | +3 | $7,842.85 | 57.3× | Claude Opus 5.6 Max | $136.87 | 1.550 | 1.537 | +0.013 |
| 6 ★ | +1 | $1,560.01 | 57.3× | Claude Opus 5.6 High | $27.23 | 1.417 | 1.409 | +0.008 |
| 7 ★ | +8 | $35.11 | 21.8× | GPT-6 Luna Medium | $1.61 | 0.278 | 0.275 | +0.003 |
| 8 ★ | +22 | $320.62 | 52.8× | GPT-6.3 Astra Low | $6.07 | 0.801 | 0.803 | -0.002 |
| 9 ★ | +1 | $4.70 | 21.8× | GPT-6 Luna Low | $0.22 | 0.121 | 0.132 | -0.010 |
| 10 ★ | +3 | $6,134.96 | 52.8× | GPT-6.3 Astra Max | $116.19 | 1.514 | 1.534 | -0.020 |
| 11 ★ | +7 | $390.71 | 42.1× | Claude Sonnet 5.6 Low | $9.28 | 1.006 | 1.030 | -0.024 |
| 12 ★ | +2 | $2,408.55 | 57.3× | Claude Opus 5.6 xHigh | $42.03 | 1.439 | 1.474 | -0.035 |
| 13 ★ | +3 | $510.10 | 42.1× | Claude Sonnet 5.6 Medium | $12.12 | 1.104 | 1.157 | -0.053 |
| 14 | +9 | $23,286.55 | 12.3× | Claude Fable 5.2 Max | $1,893.22 | 1.490 | 1.550 | -0.060 |
| 15 | +2 | $1,688.99 | 52.8× | GPT-6.3 Astra High | $31.99 | 1.372 | 1.437 | -0.065 |
| 16 | +3 | $2,491.69 | 52.8× | GPT-6.3 Astra xHigh | $47.19 | 1.407 | 1.486 | -0.078 |
| 17 | -15 | $150.11 | 21.8× | GPT-6.2 Sol Low | $6.89 | 0.786 | 0.871 | -0.086 |
| 18 | +8 | $12,391.71 | 12.3× | Claude Fable 5.2 xHigh | $1,007.46 | 1.431 | 1.550 | -0.119 |
| 19 | +2 | $964.77 | 42.1× | Claude Sonnet 5.6 High | $22.92 | 1.246 | 1.371 | -0.126 |
| 20 | +5 | $68.09 | 21.8× | GPT-6 Luna High | $3.12 | 0.344 | 0.476 | -0.132 |
| 21 | +3 | $1,862.22 | 42.1× | Claude Sonnet 5.6 xHigh | $44.23 | 1.339 | 1.479 | -0.141 |
| 22 | -21 | $324.08 | 21.8× | GPT-6.2 Sol Medium | $14.87 | 1.084 | 1.240 | -0.155 |
| 23 | +5 | $4,953.67 | 42.1× | Claude Sonnet 5.6 Max | $117.66 | 1.377 | 1.534 | -0.157 |
| 24 | +15 | $111.50 | 38.4× | Claude Haiku 5.5 Low | $2.90 | 0.285 | 0.447 | -0.162 |
| 25 | +4 | $7,220.02 | 12.3× | Claude Fable 5.2 High | $586.99 | 1.379 | 1.549 | -0.170 |
| 26 | -15 | $148.52 | 21.8× | GPT-6.1 Terra Medium | $6.81 | 0.691 | 0.866 | -0.174 |
| 27 | -24 | $466.83 | 21.8× | GPT-6.2 Sol High | $21.41 | 1.164 | 1.355 | -0.191 |
| 28 | +4 | $7,688.97 | 26.1× | Gemini 4 Neon xHigh | $294.60 | 1.346 | 1.546 | -0.200 |
| 29 | -7 | $1,014.37 | 21.8× | GPT-6.2 Sol Max | $46.53 | 1.250 | 1.485 | -0.234 |
| 30 | -18 | $598.10 | 21.8× | GPT-6.2 Sol xHigh | $27.44 | 1.172 | 1.410 | -0.239 |
| 31 | +2 | $3,035.61 | 12.3× | Claude Fable 5.2 Medium | $246.80 | 1.280 | 1.545 | -0.265 |
| 32 | +2 | $3,604.17 | 26.1× | Gemini 4 Neon High | $138.09 | 1.270 | 1.537 | -0.267 |
| 33 | -2 | $102.56 | 21.8× | GPT-6 Luna xHigh | $4.70 | 0.377 | 0.666 | -0.289 |
| 34 | -14 | $228.91 | 21.8× | GPT-6.1 Terra High | $10.50 | 0.797 | 1.091 | -0.294 |
| 35 | +2 | $4,271.66 | 26.1× | Gemini Helium xHigh | $163.67 | 1.216 | 1.540 | -0.325 |
| 36 | +7 | $7,869.06 | 8.7× | Gemini 4 Carbon High | $904.49 | 1.178 | 1.550 | -0.371 |
| 37 | -1 | $2,470.15 | 12.3× | Claude Fable 5.2 Low | $200.83 | 1.171 | 1.543 | -0.372 |
| 38 | +4 | $5,582.57 | 8.7× | Gemini 4 Carbon Medium | $641.67 | 1.166 | 1.549 | -0.383 |
| 39 | -12 | $356.49 | 21.8× | GPT-6.1 Terra xHigh | $16.35 | 0.882 | 1.274 | -0.392 |
| 40 | -5 | $932.54 | 21.8× | GPT-6.1 Terra Max | $42.78 | 1.056 | 1.476 | -0.420 |
| 41 | -1 | $168.62 | 26.1× | Gemini Helium Low | $6.46 | 0.403 | 0.837 | -0.434 |
| 42 | -1 | $1,710.99 | 26.1× | Gemini 4 Neon Medium | $65.56 | 1.066 | 1.511 | -0.445 |
| 43 | +1 | $1,699.12 | 26.1× | Gemini Helium High | $65.10 | 1.045 | 1.510 | -0.465 |
| 44 | +2 | $5,763.61 | 8.7× | Gemini 4 Carbon Low | $662.48 | 1.056 | 1.549 | -0.493 |
| 45 | +3 | $273.45 | 38.4× | Claude Haiku 5.5 Medium | $7.12 | 0.395 | 0.890 | -0.495 |
| 46 | -8 | $180.51 | 21.8× | GPT-6 Luna Max | $8.28 | 0.466 | 0.971 | -0.505 |
| 47 | -2 | $660.51 | 26.1× | Gemini Helium Medium | $25.31 | 0.774 | 1.394 | -0.620 |
| 48 | -1 | $767.50 | 26.1× | Gemini 4 Neon Low | $29.41 | 0.750 | 1.423 | -0.673 |
| 49 | +0 | $500.97 | 38.4× | Claude Haiku 5.5 High | $13.05 | 0.488 | 1.188 | -0.700 |
| 50 | +0 | $814.24 | 38.4× | Claude Haiku 5.5 xHigh | $21.20 | 0.609 | 1.352 | -0.743 |
| 51 | +0 | $1,440.90 | 38.4× | Claude Haiku 5.5 Max | $37.52 | 0.695 | 1.460 | -0.766 |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) contains full rankings for all three tiers, a comparison sheet and the underlying multipliers. The `Ranking` tab shows `$100` per month. `Ranking 20` and `Ranking 200` show the other plans.

Run `python run_all.py` after following the [setup instructions](README.md#reproduce) to regenerate the subscription workbook, charts and dashboard.
