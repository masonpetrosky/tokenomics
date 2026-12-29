# Subscription value by effort and monthly tier

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/?tier=200) · [All three tiers in Excel](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md#methodology)

**December 29, 2026.** Claude Opus 5.6 Low leads the `$20` tier. GPT-6.3 Astra Medium leads the `$100` and `$200` tiers. Each tier compares the same 49 model and effort pairs.

| Tier | Best value | Effective $/task | Quality | Value | Lead | Efficient |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [$20/mo](https://masonpetrosky.github.io/tokenomics/?tier=20#ranking) | Claude Opus 5.6 Low | $0.0224 | 165.71 | 278.90 | 1.86 | 14 |
| [$100/mo](https://masonpetrosky.github.io/tokenomics/?tier=100#ranking) | GPT-6.3 Astra Medium | $0.0209 | 168.37 | 283.65 | 5.57 | 13 |
| [$200/mo](https://masonpetrosky.github.io/tokenomics/?tier=200#ranking) | GPT-6.3 Astra Medium | $0.0208 | 168.37 | 283.82 | 5.07 | 13 |

![Ten highest-value settings per plan](outputs/subscription_tier_comparison.png)

## Reading the estimates

**Effective cost per task** equals the mean API cost divided by the plan multiplier. The estimate assumes full use of the allowance at the workload mix behind the subsidy estimates. Actual cost rises when you use less. The explorer lets you change the multipliers. These scenarios do not guarantee plan availability, current pricing or usage limits.

All tiers use the same nine-benchmark quality scores and **20.65243 points per cost doubling** as the full API ranking, even when plan costs fall below the API fit range. Value subtracts that penalty times log₂ of effective dollars per task. In each plan, “Vs. fit” subtracts the average value of that tier’s Pareto settings. The tier-specific intercept only changes the zero point. ★ marks Pareto efficiency at plan prices. Rank shifts in the workbook compare the same 49 settings at API and plan prices.

The [default list](data/plan_settings.csv) matches exact AA setting IDs. The explorer offers nine more model-level estimates behind an optional checkbox and marks these with an asterisk. Their individual efforts have unverified access. They are excluded from the figures, workbook and tables here.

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

![Subscription quality, effective prices and points above the plan line](outputs/subscription_score_vs_cost_ranking.png)

## $20 per month

| Rank | Setting | Effective $/task | Quality | Value | Vs. fit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $0.0224 | 165.71 | 278.90 | +32.72 |
| 2 ★ | Claude Opus 5.6 Medium | $0.0251 | 167.20 | 277.04 | +30.85 |
| 3 ★ | Claude Opus 5.6 High | $0.0335 | 174.20 | 275.36 | +29.17 |
| 4 ★ | Claude Opus 5.6 xHigh | $0.0525 | 178.00 | 265.77 | +19.59 |
| 5 | GPT-6.3 Astra Medium | $0.0490 | 168.37 | 258.23 | +12.05 |
| 6 ★ | Claude Opus 5.6 Max | $0.1689 | 204.50 | 257.49 | +11.31 |
| 7 | Claude Sonnet 5.6 High | $0.0310 | 148.49 | 251.97 | +5.78 |
| 8 ★ | GPT-6.3 Astra High | $0.0955 | 181.26 | 251.23 | +5.04 |
| 9 | Claude Sonnet 5.6 xHigh | $0.0605 | 166.48 | 250.04 | +3.86 |
| 10 ★ | Claude Sonnet 5.6 Medium | $0.0165 | 127.10 | 249.40 | +3.22 |
| 11 ★ | GPT-6.3 Astra xHigh | $0.1338 | 186.36 | 246.30 | +0.11 |
| 12 ★ | Claude Sonnet 5.6 Low | $0.0124 | 111.61 | 242.30 | -3.88 |
| 13 ★ | GPT-6.3 Astra Max | $0.3385 | 204.76 | 237.04 | -9.14 |
| 14 | Claude Sonnet 5.6 Max | $0.1653 | 176.30 | 229.93 | -16.25 |
| 15 | GPT-6.2 Sol High | $0.0618 | 146.41 | 229.36 | -16.83 |
| 16 | GPT-6.2 Sol Medium | $0.0461 | 133.74 | 225.41 | -20.77 |
| 17 ★ | Muse Ember 1.1 xHigh | $0.0087 | 84.05 | 225.37 | -20.81 |
| 18 | GPT-6.2 Sol Max | $0.1070 | 158.12 | 224.71 | -21.48 |
| 19 ★ | Muse Ember 1.1 Max | $0.0101 | 87.13 | 223.93 | -22.26 |
| 20 ★ | Muse Ember 1.1 High | $0.0072 | 76.52 | 223.50 | -22.68 |
| 21 | GPT-6.2 Sol xHigh | $0.0699 | 143.56 | 222.82 | -23.36 |
| 22 | GPT-6.3 Astra Low | $0.0181 | 93.93 | 213.51 | -32.67 |
| 23 | Gemini Helium xHigh | $0.1279 | 151.46 | 212.72 | -33.46 |
| 24 | Gemini 4 Neon High | $0.1495 | 156.01 | 212.63 | -33.55 |
| 25 | GPT-6.2 Sol Low | $0.0225 | 93.94 | 207.03 | -39.15 |
| 26 | Gemini 4 Neon xHigh | $0.3626 | 170.80 | 201.03 | -45.15 |
| 27 | GPT-6.1 Terra Max | $0.1010 | 131.08 | 199.39 | -46.79 |
| 28 | Gemini Helium High | $0.0746 | 120.08 | 197.42 | -48.77 |
| 29 | GPT-6.1 Terra xHigh | $0.0441 | 102.05 | 195.03 | -51.16 |
| 30 ★ | Claude Haiku 5.5 Low | $0.0038 | 27.00 | 192.95 | -53.23 |
| 31 | GPT-6.1 Terra High | $0.0307 | 87.89 | 191.70 | -54.49 |
| 32 | GPT-6.1 Terra Medium | $0.0203 | 72.65 | 188.70 | -57.49 |
| 33 | Gemini Helium Medium | $0.0311 | 81.78 | 185.17 | -61.01 |
| 34 | Gemini 4 Neon Medium | $0.1220 | 121.65 | 184.33 | -61.85 |
| 35 | GPT-6.1 Terra Low | $0.0082 | 40.49 | 183.54 | -62.64 |
| 36 | Claude Haiku 5.5 Medium | $0.0090 | 37.58 | 177.97 | -68.21 |
| 37 | Gemini 4 Neon Low | $0.0358 | 73.47 | 172.71 | -73.47 |
| 38 | Claude Haiku 5.5 xHigh | $0.0248 | 60.48 | 170.59 | -75.59 |
| 39 | Claude Haiku 5.5 High | $0.0159 | 45.70 | 169.00 | -77.19 |
| 40 | Gemini Helium Low | $0.0099 | 29.90 | 167.39 | -78.80 |
| 41 | Claude Haiku 5.5 Max | $0.0424 | 72.90 | 167.10 | -79.08 |
| 42 | Gemini 4 Carbon Medium | $0.7503 | 139.55 | 148.11 | -98.08 |
| 43 | Gemini 4 Carbon High | $0.8842 | 137.73 | 141.40 | -104.79 |
| 44 | Gemini 4 Carbon Low | $0.7884 | 127.39 | 134.47 | -111.72 |
| 45 | Claude Fable 5.2 Medium | $4.0801 | 163.61 | 121.72 | -124.47 |
| 46 | Claude Fable 5.2 Low | $3.3665 | 144.94 | 108.78 | -137.41 |
| 47 | Claude Fable 5.2 High | $9.6634 | 172.49 | 104.90 | -141.28 |
| 48 | Claude Fable 5.2 xHigh | $15.9881 | 183.96 | 101.37 | -144.81 |
| 49 | Claude Fable 5.2 Max | $28.5992 | 192.90 | 92.99 | -153.20 |

## $100 per month

| Rank | Setting | Effective $/task | Quality | Value | Vs. fit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.3 Astra Medium | $0.0209 | 168.37 | 283.65 | +33.33 |
| 2 | Claude Opus 5.6 Low | $0.0230 | 165.71 | 278.08 | +27.77 |
| 3 ★ | GPT-6.3 Astra High | $0.0407 | 181.26 | 276.64 | +26.33 |
| 4 | Claude Opus 5.6 Medium | $0.0258 | 167.20 | 276.22 | +25.90 |
| 5 ★ | Claude Opus 5.6 High | $0.0345 | 174.20 | 274.54 | +24.22 |
| 6 ★ | GPT-6.3 Astra xHigh | $0.0570 | 186.36 | 271.71 | +21.40 |
| 7 | Claude Opus 5.6 xHigh | $0.0540 | 178.00 | 264.95 | +14.64 |
| 8 ★ | GPT-6.3 Astra Max | $0.1442 | 204.76 | 262.46 | +12.14 |
| 9 | Claude Opus 5.6 Max | $0.1736 | 204.50 | 256.67 | +6.36 |
| 10 | GPT-6.2 Sol High | $0.0264 | 146.41 | 254.74 | +4.42 |
| 11 | Claude Sonnet 5.6 High | $0.0309 | 148.49 | 252.11 | +1.80 |
| 12 ★ | GPT-6.2 Sol Medium | $0.0197 | 133.74 | 250.79 | +0.48 |
| 13 | Claude Sonnet 5.6 xHigh | $0.0602 | 166.48 | 250.18 | -0.13 |
| 14 | GPT-6.2 Sol Max | $0.0457 | 158.12 | 250.09 | -0.22 |
| 15 ★ | Claude Sonnet 5.6 Medium | $0.0164 | 127.10 | 249.55 | -0.77 |
| 16 | GPT-6.2 Sol xHigh | $0.0298 | 143.56 | 248.20 | -2.11 |
| 17 ★ | Claude Sonnet 5.6 Low | $0.0124 | 111.61 | 242.44 | -7.87 |
| 18 ★ | GPT-6.3 Astra Low | $0.0077 | 93.93 | 238.93 | -11.38 |
| 19 ★ | GPT-6.2 Sol Low | $0.0096 | 93.94 | 232.42 | -17.90 |
| 20 ★ | Muse Ember 1.1 xHigh | $0.0070 | 84.05 | 231.95 | -18.37 |
| 21 | Muse Ember 1.1 Max | $0.0081 | 87.13 | 230.50 | -19.81 |
| 22 ★ | Muse Ember 1.1 High | $0.0058 | 76.52 | 230.08 | -20.23 |
| 23 | Claude Sonnet 5.6 Max | $0.1645 | 176.30 | 230.07 | -20.24 |
| 24 | GPT-6.1 Terra Max | $0.0431 | 131.08 | 224.78 | -25.54 |
| 25 | GPT-6.1 Terra xHigh | $0.0188 | 102.05 | 220.41 | -29.91 |
| 26 | GPT-6.1 Terra High | $0.0131 | 87.89 | 217.08 | -33.24 |
| 27 | GPT-6.1 Terra Medium | $0.0087 | 72.65 | 214.08 | -36.23 |
| 28 | Gemini Helium xHigh | $0.1279 | 151.46 | 212.72 | -37.59 |
| 29 | Gemini 4 Neon High | $0.1495 | 156.01 | 212.63 | -37.68 |
| 30 ★ | GPT-6.1 Terra Low | $0.0035 | 40.49 | 208.93 | -41.39 |
| 31 | Gemini 4 Neon xHigh | $0.3626 | 170.80 | 201.03 | -49.28 |
| 32 | Gemini Helium High | $0.0746 | 120.08 | 197.42 | -52.89 |
| 33 | Claude Fable 5.2 Medium | $0.3317 | 163.61 | 196.49 | -53.82 |
| 34 | Claude Haiku 5.5 Low | $0.0046 | 27.00 | 187.12 | -63.19 |
| 35 | Gemini Helium Medium | $0.0311 | 81.78 | 185.17 | -65.14 |
| 36 | Gemini 4 Neon Medium | $0.1220 | 121.65 | 184.33 | -65.98 |
| 37 | Claude Fable 5.2 Low | $0.2737 | 144.94 | 183.55 | -66.76 |
| 38 | Claude Fable 5.2 High | $0.7856 | 172.49 | 179.67 | -70.64 |
| 39 | Claude Fable 5.2 xHigh | $1.2998 | 183.96 | 176.15 | -74.17 |
| 40 | Gemini 4 Neon Low | $0.0358 | 73.47 | 172.71 | -77.60 |
| 41 | Claude Haiku 5.5 Medium | $0.0109 | 37.58 | 172.14 | -78.17 |
| 42 | Claude Fable 5.2 Max | $2.3251 | 192.90 | 167.76 | -82.55 |
| 43 | Gemini Helium Low | $0.0099 | 29.90 | 167.39 | -82.92 |
| 44 | Claude Haiku 5.5 xHigh | $0.0302 | 60.48 | 164.76 | -85.55 |
| 45 | Claude Haiku 5.5 High | $0.0194 | 45.70 | 163.17 | -87.15 |
| 46 | Claude Haiku 5.5 Max | $0.0515 | 72.90 | 161.27 | -89.04 |
| 47 | Gemini 4 Carbon Medium | $0.7503 | 139.55 | 148.11 | -102.21 |
| 48 | Gemini 4 Carbon High | $0.8842 | 137.73 | 141.40 | -108.92 |
| 49 | Gemini 4 Carbon Low | $0.7884 | 127.39 | 134.47 | -115.84 |

## $200 per month

| Rank | Setting | Effective $/task | Quality | Value | Vs. fit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.3 Astra Medium | $0.0208 | 168.37 | 283.82 | +33.14 |
| 2 | Claude Opus 5.6 Low | $0.0225 | 165.71 | 278.75 | +28.07 |
| 3 | Claude Opus 5.6 Medium | $0.0252 | 167.20 | 276.89 | +26.21 |
| 4 ★ | GPT-6.3 Astra High | $0.0405 | 181.26 | 276.81 | +26.13 |
| 5 ★ | Claude Opus 5.6 High | $0.0337 | 174.20 | 275.21 | +24.52 |
| 6 ★ | GPT-6.3 Astra xHigh | $0.0567 | 186.36 | 271.88 | +21.20 |
| 7 | Claude Opus 5.6 xHigh | $0.0528 | 178.00 | 265.62 | +14.94 |
| 8 ★ | GPT-6.3 Astra Max | $0.1434 | 204.76 | 262.62 | +11.94 |
| 9 | Claude Opus 5.6 Max | $0.1697 | 204.50 | 257.34 | +6.66 |
| 10 | GPT-6.2 Sol High | $0.0257 | 146.41 | 255.55 | +4.87 |
| 11 | Claude Sonnet 5.6 High | $0.0304 | 148.49 | 252.53 | +1.85 |
| 12 ★ | GPT-6.2 Sol Medium | $0.0191 | 133.74 | 251.60 | +0.92 |
| 13 | GPT-6.2 Sol Max | $0.0444 | 158.12 | 250.90 | +0.22 |
| 14 | Claude Sonnet 5.6 xHigh | $0.0594 | 166.48 | 250.61 | -0.07 |
| 15 ★ | Claude Sonnet 5.6 Medium | $0.0162 | 127.10 | 249.97 | -0.71 |
| 16 | GPT-6.2 Sol xHigh | $0.0290 | 143.56 | 249.01 | -1.67 |
| 17 ★ | Claude Sonnet 5.6 Low | $0.0122 | 111.61 | 242.86 | -7.82 |
| 18 ★ | GPT-6.3 Astra Low | $0.0077 | 93.93 | 239.10 | -11.58 |
| 19 | Gemini Helium xHigh | $0.0640 | 151.46 | 233.38 | -17.30 |
| 20 | Gemini 4 Neon High | $0.0747 | 156.01 | 233.28 | -17.40 |
| 21 ★ | GPT-6.2 Sol Low | $0.0093 | 93.94 | 233.22 | -17.46 |
| 22 ★ | Muse Ember 1.1 xHigh | $0.0070 | 84.05 | 231.95 | -18.73 |
| 23 | Muse Ember 1.1 Max | $0.0081 | 87.13 | 230.50 | -20.18 |
| 24 | Claude Sonnet 5.6 Max | $0.1622 | 176.30 | 230.49 | -20.19 |
| 25 ★ | Muse Ember 1.1 High | $0.0058 | 76.52 | 230.08 | -20.60 |
| 26 | GPT-6.1 Terra Max | $0.0419 | 131.08 | 225.58 | -25.10 |
| 27 | Gemini 4 Neon xHigh | $0.1813 | 170.80 | 221.69 | -29.00 |
| 28 | GPT-6.1 Terra xHigh | $0.0183 | 102.05 | 221.22 | -29.46 |
| 29 | Gemini Helium High | $0.0373 | 120.08 | 218.07 | -32.61 |
| 30 | GPT-6.1 Terra High | $0.0127 | 87.89 | 217.89 | -32.79 |
| 31 | GPT-6.1 Terra Medium | $0.0084 | 72.65 | 214.89 | -35.79 |
| 32 ★ | GPT-6.1 Terra Low | $0.0034 | 40.49 | 209.73 | -40.95 |
| 33 | Gemini Helium Medium | $0.0156 | 81.78 | 205.83 | -44.85 |
| 34 | Gemini 4 Neon Medium | $0.0610 | 121.65 | 204.98 | -45.70 |
| 35 | Claude Fable 5.2 Medium | $0.3317 | 163.61 | 196.49 | -54.19 |
| 36 | Gemini 4 Neon Low | $0.0179 | 73.47 | 193.36 | -57.32 |
| 37 | Gemini Helium Low | $0.0050 | 29.90 | 188.04 | -62.64 |
| 38 | Claude Haiku 5.5 Low | $0.0046 | 27.00 | 187.12 | -63.56 |
| 39 | Claude Fable 5.2 Low | $0.2737 | 144.94 | 183.55 | -67.13 |
| 40 | Claude Fable 5.2 High | $0.7856 | 172.49 | 179.67 | -71.01 |
| 41 | Claude Fable 5.2 xHigh | $1.2998 | 183.96 | 176.15 | -74.54 |
| 42 | Claude Haiku 5.5 Medium | $0.0109 | 37.58 | 172.14 | -78.54 |
| 43 | Gemini 4 Carbon Medium | $0.3752 | 139.55 | 168.76 | -81.92 |
| 44 | Claude Fable 5.2 Max | $2.3251 | 192.90 | 167.76 | -82.92 |
| 45 | Claude Haiku 5.5 xHigh | $0.0302 | 60.48 | 164.76 | -85.92 |
| 46 | Claude Haiku 5.5 High | $0.0194 | 45.70 | 163.17 | -87.51 |
| 47 | Gemini 4 Carbon High | $0.4421 | 137.73 | 162.05 | -88.63 |
| 48 | Claude Haiku 5.5 Max | $0.0515 | 72.90 | 161.27 | -89.41 |
| 49 | Gemini 4 Carbon Low | $0.3942 | 127.39 | 155.12 | -95.56 |
