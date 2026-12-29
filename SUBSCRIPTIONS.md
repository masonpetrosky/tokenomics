# Subscription value by effort and monthly tier

**Claude Opus 5.6 High** leads all three measured-only rankings. Its [Agent Arena Index](https://arena.ai/leaderboard/agent) is **1,380** at a median API cost of **`$2.45` per task**.

Including estimates, **Claude Opus 5.6 Low** leads at `$20` and `$200`. **GPT-6.3 Astra Low** leads at `$100`. The `$20` result is effectively a tie. Opus Low leads Medium by just 0.04 points. All three leads are small compared with the [uncertainty in the estimates](README.md#how-much-confidence-should-you-put-in-the-estimates).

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

Four interpolations and 32 extrapolations use [25% HLE-Diamond and 75% log output tokens](README.md#how-reasoning-levels-are-scaled) for both Arena scores and API prices. Including them changes the fitted line. Compare values within the same tier and view.

| Tier | Rank | Setting | Effective $/task | Arena | Value | Source |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| $20 | 1 ★ | Claude Opus 5.6 Low | $0.0287 | 1,362.0 | +70.9 | Extrapolated |
| $20 | 2 ★ | Claude Opus 5.6 Medium | $0.0333 | 1,369.2 | +70.8 | Extrapolated |
| $20 | 3 ★ | **Claude Opus 5.6 High** | $0.0416 | 1,380 | +70.8 | Measured |
| $100 | 1 ★ | GPT-6.3 Astra Low | $0.0070 | 1,271.6 | +45.2 | Extrapolated |
| $100 | 2 ★ | Claude Opus 5.6 Low | $0.0295 | 1,362.0 | +40.2 | Extrapolated |
| $100 | 3 ★ | Claude Opus 5.6 Medium | $0.0342 | 1,369.2 | +37.6 | Extrapolated |
| $200 | 1 ★ | Claude Opus 5.6 Low | $0.0288 | 1,362.0 | +30.9 | Extrapolated |
| $200 | 2 ★ | Claude Opus 5.6 Medium | $0.0334 | 1,369.2 | +29.4 | Extrapolated |
| $200 | 3 ★ | **Claude Opus 5.6 High** | $0.0418 | 1,380 | +27.3 | Measured |

![Top ten settings by subscription value, with measured settings marked by diamonds](outputs/subscription_tier_comparison.png)

## How to interpret prices

Divide each setting’s median API cost per task by the corresponding subsidy multiple. This assumes full use of the monthly allowance at the SemiAnalysis workload mix. For example, Opus High at the `$100` tier works out to `$2.45 ÷ 57.3`, or about **4.28 cents per task**. Using less of the allowance raises the effective cost. Prompt caching is already reflected in the costs.

Every tier keeps Arena scores fixed and refits the [log-cost line](README.md#curve-fit) to the efficient settings at these prices. The explorer repeats the calculation when you change a subsidy. Each multiple applies equally to a model’s efforts, preserving the [within-model effort comparisons](README.md#which-effort-is-best-for-each-model).

| Tier | Full frontier | Points per doubling | Measured frontier | Points per doubling |
| --- | ---: | ---: | ---: | ---: |
| $20 | 15 | 33.7 | 6 | 26.8 |
| $100 | 15 | 46.0 | 6 | 41.3 |
| $200 | 14 | 40.2 | 6 | 41.3 |

Reducing the fitted cost penalty by 10% changes the `$20` leader to Opus Max and the `$100` leader to Opus Low. Raising it by 10% changes the `$200` leader to Astra Low. At `$20`, Fable gets no subsidy and the price range is wide. Leaving one model out at a time gives a root mean squared error of 135.2 points for the log-cost line and 79.6 for the alternative weighted average of curves.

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
| Anthropic | 20 | -12.0 | -29.2 | -28.8 | +40.2 |
| OpenAI | 15 | -32.0 | -59.1 | -81.3 | +45.2 |
| Google | 11 | -14.3 | -67.9 | -54.8 | -13.2 |
| Muse | 3 | -15.8 | -122.4 | -123.4 | -119.1 |

Positive rank changes mean a setting ranks higher on the plan than at API prices. Rankings use unrounded values throughout.

| Rank | Change | Setting | API $/task | Multiple | Plan $/task | Arena | Fitted | Value | Source |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 ★ | +0 | GPT-6.3 Astra Low | $0.369 | 52.8× | $0.0070 | 1,271.6 | 1,226.3 | +45.2 | Extrapolated |
| 2 ★ | +1 | Claude Opus 5.6 Low | $1.690 | 57.3× | $0.0295 | 1,362.0 | 1,321.8 | +40.2 | Extrapolated |
| 3 ★ | +2 | Claude Opus 5.6 Medium | $1.959 | 57.3× | $0.0342 | 1,369.2 | 1,331.6 | +37.6 | Extrapolated |
| 4 ★ | +3 | **Claude Opus 5.6 High** | $2.45 | 57.3× | $0.0428 | 1,380 | 1,346.4 | +33.6 | Measured |
| 5 ★ | -1 | **GPT-6.3 Astra Medium** | $0.80 | 52.8× | $0.0152 | 1,309 | 1,277.6 | +31.4 | Measured |
| 6 ★ | +6 | Claude Opus 5.6 xHigh | $3.219 | 57.3× | $0.0562 | 1,393.2 | 1,364.5 | +28.7 | Extrapolated |
| 7 ★ | +3 | GPT-6.3 Astra High | $1.465 | 52.8× | $0.0277 | 1,341.6 | 1,317.7 | +23.9 | Interpolated |
| 8 | +6 | GPT-6.3 Astra xHigh | $2.051 | 52.8× | $0.0388 | 1,359.8 | 1,340.0 | +19.7 | Interpolated |
| 9 ★ | +10 | Claude Opus 5.6 Max | $6.256 | 57.3× | $0.1092 | 1,425.4 | 1,408.6 | +16.8 | Extrapolated |
| 10 ★ | +8 | **GPT-6.3 Astra Max** | $3.94 | 52.8× | $0.0746 | 1,395 | 1,383.3 | +11.7 | Measured |
| 11 | -5 | Claude Sonnet 5.6 Low | $0.462 | 42.1× | $0.0110 | 1,267.4 | 1,256.2 | +11.3 | Extrapolated |
| 12 ★ | -4 | Claude Sonnet 5.6 Medium | $0.580 | 42.1× | $0.0138 | 1,278.5 | 1,271.3 | +7.2 | Extrapolated |
| 13 | +3 | Claude Sonnet 5.6 High | $0.985 | 42.1× | $0.0234 | 1,304.1 | 1,306.4 | -2.3 | Extrapolated |
| 14 | +7 | Claude Sonnet 5.6 xHigh | $1.515 | 42.1× | $0.0360 | 1,325.0 | 1,335.0 | -10.0 | Extrapolated |
| 15 ★ | -13 | Gemini Helium Low † | $0.071 | 26.1× | $0.0027 | 1,150.3 | 1,163.6 | -13.2 | Extrapolated |
| 16 | +14 | **Claude Sonnet 5.6 Max** | $2.49 | 42.1× | $0.0591 | 1,349 | 1,367.9 | -18.9 | Measured |
| 17 | -8 | Gemini Helium Medium † | $0.184 | 26.1× | $0.0070 | 1,196.6 | 1,226.9 | -30.3 | Extrapolated |
| 18 | -7 | Gemini 4 Neon Low | $0.379 | 26.1× | $0.0145 | 1,243.7 | 1,274.7 | -31.0 | Extrapolated |
| 19 ★ | +8 | Claude Haiku 5.5 Low | $0.044 | 38.4× | $0.0011 | 1,067.2 | 1,105.8 | -38.6 | Extrapolated |
| 20 | +3 | Gemini 4 Neon Medium | $0.827 | 26.1× | $0.0317 | 1,281.5 | 1,326.5 | -45.0 | Extrapolated |
| 21 ★ | +13 | Claude Haiku 5.5 Medium | $0.066 | 38.4× | $0.0017 | 1,087.6 | 1,133.8 | -46.2 | Extrapolated |
| 22 | -2 | Gemini Helium High † | $0.446 | 26.1× | $0.0171 | 1,239.5 | 1,285.6 | -46.2 | Extrapolated |
| 23 | +8 | Gemini 4 Neon High | $1.429 | 26.1× | $0.0548 | 1,308.0 | 1,362.8 | -54.8 | Extrapolated |
| 24 | +16 | **Claude Haiku 5.5 High** | $0.11 | 38.4× | $0.0029 | 1,112 | 1,167.2 | -55.2 | Measured |
| 25 | -8 | GPT-6.1 Terra Low | $0.091 | 21.8× | $0.0042 | 1,132.7 | 1,191.8 | -59.1 | Extrapolated |
| 26 | +9 | **Gemini Helium xHigh** † | $1.12 | 26.1× | $0.0429 | 1,284 | 1,346.6 | -62.6 | Measured |
| 27 | +16 | Claude Haiku 5.5 xHigh | $0.172 | 38.4× | $0.0045 | 1,133.6 | 1,196.7 | -63.1 | Extrapolated |
| 28 | +11 | **Gemini 4 Neon xHigh** | $2.55 | 26.1× | $0.0977 | 1,336 | 1,401.2 | -65.2 | Measured |
| 29 ★ | +15 | Claude Haiku 5.5 Max | $0.263 | 38.4× | $0.0069 | 1,154.3 | 1,225.1 | -70.8 | Extrapolated |
| 30 | -2 | **GPT-6.1 Terra Medium** | $0.18 | 21.8× | $0.0083 | 1,166 | 1,237.4 | -71.4 | Measured |
| 31 | -18 | Claude Fable 5.2 Low | $1.848 | 12.3× | $0.1502 | 1,354.3 | 1,429.7 | -75.5 | Extrapolated |
| 32 | -17 | Claude Fable 5.2 Medium | $2.400 | 12.3× | $0.1951 | 1,366.9 | 1,447.1 | -80.2 | Extrapolated |
| 33 | +3 | GPT-6.1 Terra High | $0.268 | 21.8× | $0.0123 | 1,182.3 | 1,263.7 | -81.3 | Interpolated |
| 34 | -10 | Claude Fable 5.2 High | $4.747 | 12.3× | $0.3860 | 1,399.9 | 1,492.3 | -92.4 | Extrapolated |
| 35 | +7 | GPT-6.1 Terra xHigh | $0.453 | 21.8× | $0.0208 | 1,204.0 | 1,298.6 | -94.6 | Interpolated |
| 36 | +5 | GPT-6.2 Sol Low | $0.121 | 21.8× | $0.0055 | 1,113.8 | 1,210.9 | -97.0 | Extrapolated |
| 37 | -5 | Claude Fable 5.2 xHigh | $6.844 | 12.3× | $0.5564 | 1,417.6 | 1,516.5 | -98.9 | Extrapolated |
| 38 ★ | -1 | **Claude Fable 5.2 Max** | $11.09 | 12.3× | $0.9016 | 1,441 | 1,548.6 | -107.6 | Measured |
| 39 | +6 | GPT-6.2 Sol Medium | $0.303 | 21.8× | $0.0139 | 1,158.4 | 1,272.0 | -113.5 | Extrapolated |
| 40 | +6 | **GPT-6.1 Terra Max** | $1.01 | 21.8× | $0.0463 | 1,237 | 1,351.7 | -114.7 | Measured |
| 41 | -19 | Muse Ember 1.1 High † | $0.044 | 10.1× | $0.0044 | 1,076.3 | 1,195.4 | -119.1 | Extrapolated |
| 42 | +5 | GPT-6.2 Sol High | $0.495 | 21.8× | $0.0227 | 1,182.1 | 1,304.4 | -122.3 | Extrapolated |
| 43 | -18 | Muse Ember 1.1 xHigh † | $0.056 | 10.1× | $0.0056 | 1,088.0 | 1,211.5 | -123.4 | Extrapolated |
| 44 | -18 | **Muse Ember 1.1 Max** † | $0.06 | 10.1× | $0.0059 | 1,091 | 1,215.5 | -124.5 | Measured |
| 45 | -16 | Gemini 4 Carbon Low | $0.931 | 8.7× | $0.1070 | 1,280.3 | 1,407.2 | -126.9 | Extrapolated |
| 46 | +2 | GPT-6.2 Sol xHigh | $0.684 | 21.8× | $0.0314 | 1,197.8 | 1,325.9 | -128.1 | Extrapolated |
| 47 | -14 | Gemini 4 Carbon Medium | $1.275 | 8.7× | $0.1465 | 1,295.5 | 1,428.1 | -132.6 | Extrapolated |
| 48 | +1 | **GPT-6.2 Sol Max** | $1.06 | 21.8× | $0.0486 | 1,219 | 1,354.9 | -135.9 | Measured |
| 49 | -11 | **Gemini 4 Carbon High** | $1.83 | 8.7× | $0.2103 | 1,313 | 1,452.0 | -139.0 | Measured |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) includes `Ranking` for `$100`, `Ranking 20` and `Ranking 200`, plus a `Measured Only` tab for each tier. Each rank change compares with the corresponding API view. See the [build instructions](README.md#reproduce) to regenerate both workbooks and the explorer.
