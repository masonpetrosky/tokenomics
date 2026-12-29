# Subscription value by effort and monthly tier

**Claude Opus 5.6 High** wins among measured settings at all three monthly prices. Its [Agent Arena Index](https://arena.ai/leaderboard/agent) is **1,380** and median API cost is **`$2.45` per task**. **Opus 5.6 Low** leads when the estimates are included. At the `$20` tier, just 0.9 points separate the two. Low is an extrapolation from High, and that margin is much smaller than the [errors in the effort estimates](README.md#how-much-confidence-should-you-put-in-the-estimates).

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Measured only](https://masonpetrosky.github.io/tokenomics/?measured=1) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

## Measured settings only

These rankings use the 13 settings with a reported score and price on December 28, 2026. The effective subscription costs are estimates in both views. ★ marks a Pareto-efficient setting and **bold** marks a direct Arena measurement. A † identifies preliminary data, including estimates that depend on it.

| Tier | Rank | Setting | Effective $/task | Arena | Value | Source |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| $20 | 1 ★ | **Claude Opus 5.6 High** | $0.0416 | 1,380 | +100.3 | Measured |
| $20 | 2 ★ | **GPT-6.3 Astra Max** | $0.1751 | 1,395 | +59.7 | Measured |
| $20 | 3 | **Claude Sonnet 5.6 Max** | $0.0594 | 1,349 | +55.5 | Measured |
| $100 | 1 ★ | **Claude Opus 5.6 High** | $0.0428 | 1,380 | +61.8 | Measured |
| $100 | 2 ★ | **GPT-6.3 Astra Medium** | $0.0152 | 1,309 | +52.7 | Measured |
| $100 | 3 ★ | **GPT-6.3 Astra Max** | $0.0746 | 1,395 | +43.6 | Measured |
| $200 | 1 ★ | **Claude Opus 5.6 High** | $0.0418 | 1,380 | +62.6 | Measured |
| $200 | 2 ★ | **GPT-6.3 Astra Medium** | $0.0151 | 1,309 | +52.3 | Measured |
| $200 | 3 ★ | **GPT-6.3 Astra Max** | $0.0742 | 1,395 | +43.4 | Measured |

## All 49 settings

The 36 additional settings use [within-model scaling](README.md#how-reasoning-levels-are-scaled). Including them changes the fitted line. Compare values within the same tier and view.

| Tier | Rank | Setting | Effective $/task | Arena | Value | Source |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| $20 | 1 ★ | Claude Opus 5.6 Low | $0.0292 | 1,366.5 | +77.2 | Extrapolated |
| $20 | 2 ★ | **Claude Opus 5.6 High** | $0.0416 | 1,380 | +76.3 | Measured |
| $20 | 3 ★ | Claude Opus 5.6 Medium | $0.0326 | 1,368.8 | +74.9 | Extrapolated |
| $100 | 1 ★ | Claude Opus 5.6 Low | $0.0300 | 1,366.5 | +51.7 | Extrapolated |
| $100 | 2 ★ | Claude Opus 5.6 Medium | $0.0335 | 1,368.8 | +47.1 | Extrapolated |
| $100 | 3 ★ | Claude Sonnet 5.6 High | $0.0146 | 1,314.4 | +43.6 | Extrapolated |
| $200 | 1 ★ | Claude Opus 5.6 Low | $0.0293 | 1,366.5 | +53.6 | Extrapolated |
| $200 | 2 ★ | Claude Opus 5.6 Medium | $0.0328 | 1,368.8 | +48.8 | Extrapolated |
| $200 | 3 ★ | Claude Sonnet 5.6 High | $0.0144 | 1,314.4 | +46.2 | Extrapolated |

![Top ten settings by subscription value, with measured settings marked by diamonds](outputs/subscription_tier_comparison.png)

## How to interpret prices

Divide each setting’s median API cost per task by the corresponding subsidy multiple. This assumes full use of the monthly allowance at the SemiAnalysis workload mix. For example, Opus High at the `$100` tier works out to `$2.45 ÷ 57.3`, or about **4.28 cents per task**. Using less of the allowance raises the effective cost. Prompt caching is already reflected in the costs.

Every tier keeps Arena scores fixed and refits the [log-cost line](README.md#curve-fit) to the efficient settings at these prices. The explorer repeats the calculation when you change a subsidy. Each multiple applies equally to a model’s efforts, preserving the [within-model effort comparisons](README.md#which-effort-is-best-for-each-model).

| Tier | Full frontier | Points per doubling | Measured frontier | Points per doubling |
| --- | ---: | ---: | ---: | ---: |
| $20 | 16 | 28.2 | 6 | 26.8 |
| $100 | 18 | 42.4 | 6 | 41.3 |
| $200 | 19 | 43.6 | 6 | 41.3 |

At `$20`, a cost penalty 10% smaller than the fitted 28.2 points per doubling favors Opus High over Low. The frontier at this tier also spans a wide price range because Fable gets no subsidy. The fitted line is a consistent way to charge for cost across plans, but it predicts held-out models less accurately here. The `$20` error is 147.5 points for the line and 64.3 for the alternative weighted average of curves.

### SemiAnalysis subsidy multiples

The [subsidy workbook](data/subscription_subsidies.xlsx) expresses the API value of each monthly allowance as a multiple of the plan price.

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.6` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra, measured on Opus 5.5 |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.6` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra, measured on Sonnet 5.5 |
| **Anthropic** | `Claude Haiku 5.5` | **46.7×** | **38.4×** | **38.4×** | Pro / Max / Ultra mapped to Max |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** | **8.7×** | **17.4×** | Pro / Ultra 5x / Ultra 20x |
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
| Anthropic | 20 | -3.5 | -11.2 | -17.9 | +51.7 |
| OpenAI | 15 | -38.8 | -60.7 | -80.8 | +37.5 |
| Google | 11 | -30.9 | -74.6 | -66.5 | -31.8 |
| Muse | 3 | -4.8 | -124.6 | -124.8 | -124.0 |

Positive rank changes mean a setting ranks higher on the plan than at API prices. Rankings use unrounded values throughout.

| Rank | Change | Setting | API $/task | Multiple | Plan $/task | Arena | Fitted | Value | Source |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 ★ | +5 | Claude Opus 5.6 Low | $1.719 | 57.3× | $0.0300 | 1,366.5 | 1,314.8 | +51.7 | Extrapolated |
| 2 ★ | +8 | Claude Opus 5.6 Medium | $1.921 | 57.3× | $0.0335 | 1,368.8 | 1,321.6 | +47.1 | Extrapolated |
| 3 ★ | -1 | Claude Sonnet 5.6 High | $0.615 | 42.1× | $0.0146 | 1,314.4 | 1,270.8 | +43.6 | Extrapolated |
| 4 ★ | +8 | **Claude Opus 5.6 High** | $2.45 | 57.3× | $0.0428 | 1,380 | 1,336.5 | +43.5 | Measured |
| 5 ★ | -4 | Claude Sonnet 5.6 Medium | $0.358 | 42.1× | $0.0085 | 1,279.7 | 1,237.7 | +42.0 | Extrapolated |
| 6 ★ | +5 | GPT-6.3 Astra High | $1.389 | 52.8× | $0.0263 | 1,344.3 | 1,306.8 | +37.5 | Interpolated |
| 7 | +0 | **GPT-6.3 Astra Medium** | $0.80 | 52.8× | $0.0152 | 1,309 | 1,273.1 | +35.9 | Measured |
| 8 ★ | -5 | Claude Sonnet 5.6 Low | $0.285 | 42.1× | $0.0068 | 1,255.8 | 1,223.8 | +32.0 | Extrapolated |
| 9 ★ | -4 | Claude Sonnet 5.6 xHigh | $1.079 | 42.1× | $0.0256 | 1,336.8 | 1,305.2 | +31.6 | Extrapolated |
| 10 | +3 | GPT-6.3 Astra xHigh | $1.882 | 52.8× | $0.0356 | 1,356.9 | 1,325.4 | +31.5 | Interpolated |
| 11 ★ | +14 | Claude Opus 5.6 xHigh | $3.545 | 57.3× | $0.0619 | 1,385.7 | 1,359.1 | +26.6 | Extrapolated |
| 12 ★ | +10 | **GPT-6.3 Astra Max** | $3.94 | 52.8× | $0.0746 | 1,395 | 1,370.6 | +24.4 | Measured |
| 13 ★ | +31 | Claude Opus 5.6 Max | $9.673 | 57.3× | $0.1688 | 1,415.1 | 1,420.5 | -5.4 | Extrapolated |
| 14 | +16 | **Claude Sonnet 5.6 Max** | $2.49 | 42.1× | $0.0591 | 1,349 | 1,356.3 | -7.3 | Measured |
| 15 | -11 | Claude Fable 5.2 Medium | $1.949 | 12.3× | $0.1584 | 1,388.2 | 1,416.6 | -28.4 | Extrapolated |
| 16 ★ | +19 | GPT-6.3 Astra Low | $0.355 | 52.8× | $0.0067 | 1,192.5 | 1,223.4 | -30.9 | Extrapolated |
| 17 | +2 | Gemini 4 Neon High | $1.333 | 26.1× | $0.0511 | 1,315.5 | 1,347.4 | -31.8 | Extrapolated |
| 18 ★ | -9 | Claude Haiku 5.5 Low | $0.031 | 38.4× | $0.0008 | 1,060.7 | 1,093.0 | -32.3 | Extrapolated |
| 19 | +5 | Gemini 4 Neon Medium | $0.709 | 26.1× | $0.0272 | 1,265.5 | 1,308.8 | -43.3 | Extrapolated |
| 20 | -12 | Claude Fable 5.2 Low | $1.642 | 12.3× | $0.1335 | 1,361.0 | 1,406.1 | -45.2 | Extrapolated |
| 21 | +2 | Gemini Helium High † | $0.508 | 26.1× | $0.0194 | 1,240.6 | 1,288.3 | -47.7 | Extrapolated |
| 22 | -7 | Claude Fable 5.2 High | $4.090 | 12.3× | $0.3325 | 1,411.9 | 1,462.0 | -50.1 | Extrapolated |
| 23 ★ | -2 | Claude Haiku 5.5 Medium | $0.066 | 38.4× | $0.0017 | 1,088.9 | 1,139.7 | -50.7 | Extrapolated |
| 24 | +14 | **Gemini 4 Neon xHigh** | $2.55 | 26.1× | $0.0977 | 1,336 | 1,387.0 | -51.0 | Measured |
| 25 | +9 | **Gemini Helium xHigh** † | $1.12 | 26.1× | $0.0429 | 1,284 | 1,336.7 | -52.7 | Measured |
| 26 ★ | +7 | Claude Haiku 5.5 xHigh | $0.166 | 38.4× | $0.0043 | 1,141.6 | 1,196.5 | -54.9 | Extrapolated |
| 27 ★ | +5 | **Claude Haiku 5.5 High** | $0.11 | 38.4× | $0.0029 | 1,112 | 1,171.2 | -59.2 | Measured |
| 28 | +12 | Claude Haiku 5.5 Max | $0.270 | 38.4× | $0.0070 | 1,163.3 | 1,226.0 | -62.7 | Extrapolated |
| 29 ★ | -2 | Claude Fable 5.2 xHigh | $6.469 | 12.3× | $0.5260 | 1,425.2 | 1,490.0 | -64.8 | Extrapolated |
| 30 | -1 | Gemini Helium Medium † | $0.229 | 26.1× | $0.0088 | 1,173.1 | 1,239.6 | -66.5 | Extrapolated |
| 31 | -13 | **GPT-6.1 Terra Medium** | $0.18 | 21.8× | $0.0083 | 1,166 | 1,235.9 | -69.9 | Measured |
| 32 | -4 | GPT-6.1 Terra High | $0.270 | 21.8× | $0.0124 | 1,186.5 | 1,260.8 | -74.3 | Interpolated |
| 33 | +6 | Gemini 4 Neon Low | $0.358 | 26.1× | $0.0137 | 1,188.7 | 1,267.0 | -78.4 | Extrapolated |
| 34 | -14 | GPT-6.1 Terra Low | $0.086 | 21.8× | $0.0040 | 1,110.2 | 1,190.9 | -80.8 | Extrapolated |
| 35 ★ | +6 | **Claude Fable 5.2 Max** | $11.09 | 12.3× | $0.9016 | 1,441 | 1,523.0 | -82.0 | Measured |
| 36 | +0 | GPT-6.1 Terra xHigh | $0.410 | 21.8× | $0.0188 | 1,202.9 | 1,286.3 | -83.4 | Interpolated |
| 37 | -6 | Gemini Helium Low † | $0.072 | 26.1× | $0.0027 | 1,082.3 | 1,168.5 | -86.2 | Extrapolated |
| 38 | +8 | **GPT-6.1 Terra Max** | $1.01 | 21.8× | $0.0463 | 1,237 | 1,341.4 | -104.4 | Measured |
| 39 | -13 | Gemini 4 Carbon Medium | $1.362 | 8.7× | $0.1566 | 1,309.5 | 1,415.9 | -106.4 | Extrapolated |
| 40 | +5 | GPT-6.2 Sol High | $0.548 | 21.8× | $0.0251 | 1,197.5 | 1,304.0 | -106.4 | Extrapolated |
| 41 | +2 | GPT-6.2 Sol Medium | $0.401 | 21.8× | $0.0184 | 1,178.2 | 1,285.0 | -106.8 | Extrapolated |
| 42 | +5 | GPT-6.2 Sol xHigh | $0.676 | 21.8× | $0.0310 | 1,199.7 | 1,316.9 | -117.2 | Extrapolated |
| 43 | -6 | **Gemini 4 Carbon High** | $1.83 | 8.7× | $0.2103 | 1,313 | 1,433.9 | -120.9 | Measured |
| 44 | -30 | Muse Ember 1.1 High † | $0.042 | 10.1× | $0.0042 | 1,070.2 | 1,194.2 | -124.0 | Extrapolated |
| 45 | -28 | **Muse Ember 1.1 Max** † | $0.06 | 10.1× | $0.0059 | 1,091 | 1,215.8 | -124.8 | Measured |
| 46 | -30 | Muse Ember 1.1 xHigh † | $0.052 | 10.1× | $0.0052 | 1,082.3 | 1,207.2 | -124.8 | Extrapolated |
| 47 | +2 | **GPT-6.2 Sol Max** | $1.06 | 21.8× | $0.0486 | 1,219 | 1,344.4 | -125.4 | Measured |
| 48 | -6 | Gemini 4 Carbon Low | $1.412 | 8.7× | $0.1623 | 1,282.5 | 1,418.1 | -135.6 | Extrapolated |
| 49 | -1 | GPT-6.2 Sol Low | $0.209 | 21.8× | $0.0096 | 1,105.1 | 1,244.9 | -139.8 | Extrapolated |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) includes `Ranking` for `$100`, `Ranking 20` and `Ranking 200`, plus a `Measured Only` tab for each tier. Each rank change compares with the corresponding API view. See the [build instructions](README.md#reproduce) to regenerate both workbooks and the explorer.
