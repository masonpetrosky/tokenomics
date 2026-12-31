# Subscription value by effort and monthly tier

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/?tier=200) · [All three tiers in Excel](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md#methodology)

<!-- generated:summary -->
**December 29, 2026.** Each tier compares the same 49 model and effort pairs.

| Tier | Best value | Effective $/task | Quality | Value | Lead | Efficient |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [$20/mo](https://masonpetrosky.github.io/tokenomics/?tier=20#ranking) | Claude Opus 5.6 Low | $0.0224 | 165.72 | 278.92 | 1.86 | 14 |
| [$100/mo](https://masonpetrosky.github.io/tokenomics/?tier=100#ranking) | GPT-6.3 Astra Medium | $0.0209 | 168.37 | 283.66 | 5.56 | 13 |
| [$200/mo](https://masonpetrosky.github.io/tokenomics/?tier=200#ranking) | GPT-6.3 Astra Medium | $0.0208 | 168.37 | 283.83 | 5.06 | 13 |

At `$20`, using twice the parent Astra allowance puts **Claude Opus 5.6 low** first. At three times it, **Claude Opus 5.6 low** leads.

At `$100`, using twice the parent Astra allowance puts **Claude Opus 5.6 low** first. At three times it, **GPT-6.3 Astra medium** leads.

At `$200`, using twice the parent Astra allowance puts **Claude Opus 5.6 low** first. At three times it, **GPT-6.3 Astra medium** leads.
<!-- end:summary -->

![Ten highest-value settings per plan](outputs/subscription_tier_comparison.png)

## Reading the estimates

**Effective cost per task** equals the mean API cost divided by the plan multiplier. The estimate assumes full use of the allowance at the workload mix behind the subsidy estimates. Actual cost rises when you use less. The explorer lets you change the multipliers. These scenarios do not guarantee plan availability, current pricing or usage limits.

<!-- generated:comparison -->
All tiers use the same quality scores and **20.65553 points per cost doubling** as the full API ranking, even when plan costs fall below the API fit range. Value subtracts that penalty times log₂ of effective dollars per task. In each plan, “Vs. fit” subtracts the average value of that tier’s Pareto settings. ★ marks Pareto efficiency at plan prices. Rank shifts compare the same 49 settings at API and plan prices.

The [default list](data/plan_settings.csv) matches exact AA setting IDs. The explorer offers 9 additional model-level estimates marked with an asterisk. Their individual efforts have unverified access. They are excluded from the figures, workbook and tables here.
<!-- end:comparison -->

Each chart panel has its own scale and fitted baseline. Compare bars within a panel. In the explorer the leading plan shows the multiplier at which it ties the strongest competitor outside its slider group. That calculation varies all efforts in the group together and holds other groups fixed. It describes the selected scenario, including any custom multipliers. A flat price penalty yields no switching threshold.

The **Astra scenarios** worksheet changes the GPT-6.3 Astra multiplier to one, two and three times the GPT-6.2 Astra parent multiplier in each tier. The $20 parent estimate uses the Sol Plus-to-Pro ratio. All other families stay fixed. The tie multiplier is the threshold against the best setting outside Astra.

### Monthly coverage

The explorer uses each plan’s monthly fee divided by its effective hourly rate. For example, Muse Power uses $50 in the $100 comparison tier. The workbook lists **Billing** and **Monthly fee USD** for each ranked setting. Rows marked **Separate API** remain in price comparisons, but have no included dollar allowance and cannot pass the monthly plan budget filter. Output-token budgets are independent workload estimates.

### SemiAnalysis subsidy multiples

The [subsidy workbook](data/subscription_subsidies.xlsx) expresses the API value of each monthly allowance as a multiple of the plan price.

<!-- generated:pricing -->
| Provider | Model | $20 tier | $100 tier | $200 tier | Basis |
| --- | --- |  ---: | ---: | ---: | --- |
| Anthropic | Claude Fable 5.2 | Separate API | 12.3× ($100 fee) | 12.3× ($200 fee) | Workbook estimate |
| Anthropic | Claude Haiku 5.5 | 46.7× ($20 fee) | 38.4× ($100 fee) | 38.4× ($200 fee) | Workbook estimate |
| Anthropic | Claude Opus 5.6 | 58.9× ($20 fee) | 57.3× ($100 fee) | 58.6× ($200 fee) | Transferred from Opus 5.5 |
| Anthropic | Claude Sonnet 5.6 | 41.9× ($20 fee) | 42.1× ($100 fee) | 42.7× ($200 fee) | Transferred from Sonnet 5.5 |
| OpenAI | GPT-6.1 Terra | 9.3× ($20 fee) | 21.8× ($100 fee) | 22.4× ($200 fee) | Transferred from Sol |
| OpenAI | GPT-6.2 Sol | 9.3× ($20 fee) | 21.8× ($100 fee) | 22.4× ($200 fee) | Workbook estimate |
| OpenAI | GPT-6.3 Astra | 22.5× ($20 fee) | 52.8× ($100 fee) | 53.1× ($200 fee) | Assumed from 3× GPT-6.2 Astra (Plus scaled via Sol ratio) |
| Google | Gemini 4 Carbon | 8.7× ($20 fee) | 8.7× ($100 fee) | 17.4× ($200 fee) | Workbook estimate |
| Google | Gemini 4 Neon | 26.1× ($20 fee) | 26.1× ($100 fee) | 52.2× ($200 fee) | Workbook estimate |
| Google | Gemini Helium | 26.1× ($20 fee) | 26.1× ($100 fee) | 52.2× ($200 fee) | Transferred from Gemini 4 Neon |
| Muse | Muse Ember 1.1 | 8.1× ($15 fee) | 10.1× ($50 fee) | 10.1× ($200 fee) | Transferred from Muse Wonder |
<!-- end:pricing -->

- **Opus 5.6 and Sonnet 5.6** use the multiples measured on the 5.5 versions, which assumes the new models draw down the allowance at the same rate.
- **Fable 5.2** uses API pricing at the `$20` tier because Claude Pro doesn’t include it.
- **Gemini Helium** uses the Gemini 4 Neon multiples. SemiAnalysis’s December 18 estimates for Helium, [reported by FourWeekMBA](https://fourweekmba.com/ai-semianalysis-200-buys-72b-gemini-helium-tokens-5-5x-astra/), give almost the same values.
- **GPT-6.3 Astra** assumes three times the GPT-6.2 Astra allowance. For Astra on Plus in Work/Codex, the `$20` estimate scales Pro 100 by the GPT-6.2 Sol ratio (9.3 / 21.8) and applies the same increase.
- **Muse Ember 1.1** uses the Muse Wonder multiples, which date from before Ember 1.1 was released. The `$20` tier uses the Muse Code High plan at `$15` per month, and the `$100` tier uses the Power plan at `$50`. The `$200` tier uses the Maximum plan. [Meta’s limits](https://dev.meta.ai/products/muse-code) give it four times Power’s usage at four times the price, so it gets the same multiple.

<!-- generated:primary -->
## Results at $100 per month
<!-- end:primary -->

![Subscription quality, effective prices and points above the plan line](outputs/subscription_score_vs_cost_ranking.png)

## $20 per month

<!-- generated:tier-20 -->
| Rank | Setting | Effective $/task | Quality | Value | Vs. fit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | Claude Opus 5.6 Low | $0.0224 | 165.72 | 278.92 | +32.72 |
| 2 ★ | Claude Opus 5.6 Medium | $0.0251 | 167.21 | 277.06 | +30.86 |
| 3 ★ | Claude Opus 5.6 High | $0.0335 | 174.21 | 275.38 | +29.18 |
| 4 ★ | Claude Opus 5.6 xHigh | $0.0525 | 178.01 | 265.80 | +19.59 |
| 5 | GPT-6.3 Astra Medium | $0.0490 | 168.37 | 258.24 | +12.04 |
| 6 ★ | Claude Opus 5.6 Max | $0.1689 | 204.51 | 257.52 | +11.31 |
| 7 | Claude Sonnet 5.6 High | $0.0310 | 148.49 | 251.99 | +5.78 |
| 8 ★ | GPT-6.3 Astra High | $0.0955 | 181.27 | 251.24 | +5.04 |
| 9 | Claude Sonnet 5.6 xHigh | $0.0605 | 166.49 | 250.06 | +3.86 |
| 10 ★ | Claude Sonnet 5.6 Medium | $0.0165 | 127.10 | 249.42 | +3.22 |
| 11 ★ | GPT-6.3 Astra xHigh | $0.1338 | 186.37 | 246.32 | +0.11 |
| 12 ★ | Claude Sonnet 5.6 Low | $0.0124 | 111.61 | 242.31 | -3.89 |
| 13 ★ | GPT-6.3 Astra Max | $0.3385 | 204.78 | 237.06 | -9.14 |
| 14 | Claude Sonnet 5.6 Max | $0.1653 | 176.31 | 229.95 | -16.25 |
| 15 | GPT-6.2 Sol High | $0.0618 | 146.41 | 229.37 | -16.83 |
| 16 | GPT-6.2 Sol Medium | $0.0461 | 133.74 | 225.43 | -20.78 |
| 17 ★ | Muse Ember 1.1 xHigh | $0.0087 | 84.05 | 225.39 | -20.81 |
| 18 | GPT-6.2 Sol Max | $0.1070 | 158.13 | 224.72 | -21.48 |
| 19 ★ | Muse Ember 1.1 Max | $0.0101 | 87.13 | 223.95 | -22.25 |
| 20 ★ | Muse Ember 1.1 High | $0.0072 | 76.51 | 223.52 | -22.68 |
| 21 | GPT-6.2 Sol xHigh | $0.0699 | 143.57 | 222.84 | -23.37 |
| 22 | GPT-6.3 Astra Low | $0.0181 | 93.91 | 213.51 | -32.69 |
| 23 | Gemini Helium xHigh | $0.1279 | 151.47 | 212.75 | -33.46 |
| 24 | Gemini 4 Neon High | $0.1495 | 156.01 | 212.65 | -33.56 |
| 25 | GPT-6.2 Sol Low | $0.0225 | 93.92 | 207.03 | -39.17 |
| 26 | Gemini 4 Neon xHigh | $0.3626 | 170.81 | 201.05 | -45.16 |
| 27 | GPT-6.1 Terra Max | $0.1010 | 131.08 | 199.40 | -46.81 |
| 28 | Gemini Helium High | $0.0746 | 120.08 | 197.44 | -48.77 |
| 29 | GPT-6.1 Terra xHigh | $0.0441 | 102.04 | 195.03 | -51.18 |
| 30 ★ | Claude Haiku 5.5 Low | $0.0038 | 26.98 | 192.95 | -53.25 |
| 31 | GPT-6.1 Terra High | $0.0307 | 87.88 | 191.70 | -54.51 |
| 32 | GPT-6.1 Terra Medium | $0.0203 | 72.63 | 188.69 | -57.51 |
| 33 | Gemini Helium Medium | $0.0311 | 81.78 | 185.19 | -61.01 |
| 34 | Gemini 4 Neon Medium | $0.1220 | 121.65 | 184.34 | -61.86 |
| 35 | GPT-6.1 Terra Low | $0.0082 | 40.46 | 183.54 | -62.67 |
| 36 | Claude Haiku 5.5 Medium | $0.0090 | 37.57 | 177.99 | -68.22 |
| 37 | Gemini 4 Neon Low | $0.0358 | 73.46 | 172.71 | -73.49 |
| 38 | Claude Haiku 5.5 xHigh | $0.0248 | 60.48 | 170.61 | -75.60 |
| 39 | Claude Haiku 5.5 High | $0.0159 | 45.69 | 169.01 | -77.19 |
| 40 | Gemini Helium Low | $0.0099 | 29.88 | 167.39 | -78.81 |
| 41 | Claude Haiku 5.5 Max | $0.0424 | 72.90 | 167.12 | -79.09 |
| 42 | Gemini 4 Carbon Medium | $0.7503 | 139.55 | 148.11 | -98.09 |
| 43 | Gemini 4 Carbon High | $0.8842 | 137.74 | 141.40 | -104.80 |
| 44 | Gemini 4 Carbon Low | $0.7884 | 127.39 | 134.47 | -111.73 |
| 45 | Claude Fable 5.2 Medium | $4.0801 | 163.62 | 121.72 | -124.48 |
| 46 | Claude Fable 5.2 Low | $3.3665 | 144.95 | 108.77 | -137.43 |
| 47 | Claude Fable 5.2 High | $9.6634 | 172.50 | 104.90 | -141.30 |
| 48 | Claude Fable 5.2 xHigh | $15.9881 | 183.97 | 101.37 | -144.83 |
| 49 | Claude Fable 5.2 Max | $28.5992 | 192.92 | 92.99 | -153.22 |
<!-- end:tier-20 -->

## $100 per month

<!-- generated:tier-100 -->
| Rank | Setting | Effective $/task | Quality | Value | Vs. fit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.3 Astra Medium | $0.0209 | 168.37 | 283.66 | +33.34 |
| 2 | Claude Opus 5.6 Low | $0.0230 | 165.72 | 278.10 | +27.77 |
| 3 ★ | GPT-6.3 Astra High | $0.0407 | 181.27 | 276.66 | +26.34 |
| 4 | Claude Opus 5.6 Medium | $0.0258 | 167.21 | 276.24 | +25.91 |
| 5 ★ | Claude Opus 5.6 High | $0.0345 | 174.21 | 274.56 | +24.23 |
| 6 ★ | GPT-6.3 Astra xHigh | $0.0570 | 186.37 | 271.74 | +21.41 |
| 7 | Claude Opus 5.6 xHigh | $0.0540 | 178.01 | 264.98 | +14.65 |
| 8 ★ | GPT-6.3 Astra Max | $0.1442 | 204.78 | 262.48 | +12.15 |
| 9 | Claude Opus 5.6 Max | $0.1736 | 204.51 | 256.70 | +6.37 |
| 10 | GPT-6.2 Sol High | $0.0264 | 146.41 | 254.76 | +4.43 |
| 11 | Claude Sonnet 5.6 High | $0.0309 | 148.49 | 252.13 | +1.80 |
| 12 ★ | GPT-6.2 Sol Medium | $0.0197 | 133.74 | 250.81 | +0.48 |
| 13 | Claude Sonnet 5.6 xHigh | $0.0602 | 166.49 | 250.21 | -0.12 |
| 14 | GPT-6.2 Sol Max | $0.0457 | 158.13 | 250.11 | -0.22 |
| 15 ★ | Claude Sonnet 5.6 Medium | $0.0164 | 127.10 | 249.56 | -0.77 |
| 16 | GPT-6.2 Sol xHigh | $0.0298 | 143.57 | 248.22 | -2.11 |
| 17 ★ | Claude Sonnet 5.6 Low | $0.0124 | 111.61 | 242.46 | -7.87 |
| 18 ★ | GPT-6.3 Astra Low | $0.0077 | 93.91 | 238.93 | -11.40 |
| 19 ★ | GPT-6.2 Sol Low | $0.0096 | 93.92 | 232.42 | -17.91 |
| 20 ★ | Muse Ember 1.1 xHigh | $0.0070 | 84.05 | 231.97 | -18.36 |
| 21 | Muse Ember 1.1 Max | $0.0081 | 87.13 | 230.53 | -19.80 |
| 22 ★ | Muse Ember 1.1 High | $0.0058 | 76.51 | 230.10 | -20.23 |
| 23 | Claude Sonnet 5.6 Max | $0.1645 | 176.31 | 230.09 | -20.23 |
| 24 | GPT-6.1 Terra Max | $0.0431 | 131.08 | 224.78 | -25.55 |
| 25 | GPT-6.1 Terra xHigh | $0.0188 | 102.04 | 220.41 | -29.91 |
| 26 | GPT-6.1 Terra High | $0.0131 | 87.88 | 217.08 | -33.25 |
| 27 | GPT-6.1 Terra Medium | $0.0087 | 72.63 | 214.08 | -36.25 |
| 28 | Gemini Helium xHigh | $0.1279 | 151.47 | 212.75 | -37.58 |
| 29 | Gemini 4 Neon High | $0.1495 | 156.01 | 212.65 | -37.68 |
| 30 ★ | GPT-6.1 Terra Low | $0.0035 | 40.46 | 208.92 | -41.41 |
| 31 | Gemini 4 Neon xHigh | $0.3626 | 170.81 | 201.05 | -49.28 |
| 32 | Gemini Helium High | $0.0746 | 120.08 | 197.44 | -52.89 |
| 33 | Claude Fable 5.2 Medium | $0.3317 | 163.62 | 196.50 | -53.82 |
| 34 | Claude Haiku 5.5 Low | $0.0046 | 26.98 | 187.12 | -63.21 |
| 35 | Gemini Helium Medium | $0.0311 | 81.78 | 185.19 | -65.14 |
| 36 | Gemini 4 Neon Medium | $0.1220 | 121.65 | 184.34 | -65.99 |
| 37 | Claude Fable 5.2 Low | $0.2737 | 144.95 | 183.56 | -66.77 |
| 38 | Claude Fable 5.2 High | $0.7856 | 172.50 | 179.69 | -70.64 |
| 39 | Claude Fable 5.2 xHigh | $1.2998 | 183.97 | 176.16 | -74.17 |
| 40 | Gemini 4 Neon Low | $0.0358 | 73.46 | 172.71 | -77.62 |
| 41 | Claude Haiku 5.5 Medium | $0.0109 | 37.57 | 172.15 | -78.17 |
| 42 | Claude Fable 5.2 Max | $2.3251 | 192.92 | 167.77 | -82.56 |
| 43 | Gemini Helium Low | $0.0099 | 29.88 | 167.39 | -82.94 |
| 44 | Claude Haiku 5.5 xHigh | $0.0302 | 60.48 | 164.78 | -85.55 |
| 45 | Claude Haiku 5.5 High | $0.0194 | 45.69 | 163.18 | -87.15 |
| 46 | Claude Haiku 5.5 Max | $0.0515 | 72.90 | 161.29 | -89.04 |
| 47 | Gemini 4 Carbon Medium | $0.7503 | 139.55 | 148.11 | -102.22 |
| 48 | Gemini 4 Carbon High | $0.8842 | 137.74 | 141.40 | -108.92 |
| 49 | Gemini 4 Carbon Low | $0.7884 | 127.39 | 134.47 | -115.85 |
<!-- end:tier-100 -->

## $200 per month

<!-- generated:tier-200 -->
| Rank | Setting | Effective $/task | Quality | Value | Vs. fit |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.3 Astra Medium | $0.0208 | 168.37 | 283.83 | +33.14 |
| 2 | Claude Opus 5.6 Low | $0.0225 | 165.72 | 278.77 | +28.07 |
| 3 | Claude Opus 5.6 Medium | $0.0252 | 167.21 | 276.91 | +26.21 |
| 4 ★ | GPT-6.3 Astra High | $0.0405 | 181.27 | 276.83 | +26.14 |
| 5 ★ | Claude Opus 5.6 High | $0.0337 | 174.21 | 275.23 | +24.53 |
| 6 ★ | GPT-6.3 Astra xHigh | $0.0567 | 186.37 | 271.90 | +21.21 |
| 7 | Claude Opus 5.6 xHigh | $0.0528 | 178.01 | 265.65 | +14.95 |
| 8 ★ | GPT-6.3 Astra Max | $0.1434 | 204.78 | 262.65 | +11.95 |
| 9 | Claude Opus 5.6 Max | $0.1697 | 204.51 | 257.36 | +6.67 |
| 10 | GPT-6.2 Sol High | $0.0257 | 146.41 | 255.57 | +4.87 |
| 11 | Claude Sonnet 5.6 High | $0.0304 | 148.49 | 252.55 | +1.86 |
| 12 ★ | GPT-6.2 Sol Medium | $0.0191 | 133.74 | 251.62 | +0.92 |
| 13 | GPT-6.2 Sol Max | $0.0444 | 158.13 | 250.92 | +0.22 |
| 14 | Claude Sonnet 5.6 xHigh | $0.0594 | 166.49 | 250.63 | -0.07 |
| 15 ★ | Claude Sonnet 5.6 Medium | $0.0162 | 127.10 | 249.98 | -0.71 |
| 16 | GPT-6.2 Sol xHigh | $0.0290 | 143.57 | 249.03 | -1.67 |
| 17 ★ | Claude Sonnet 5.6 Low | $0.0122 | 111.61 | 242.88 | -7.82 |
| 18 ★ | GPT-6.3 Astra Low | $0.0077 | 93.91 | 239.10 | -11.60 |
| 19 | Gemini Helium xHigh | $0.0640 | 151.47 | 233.40 | -17.29 |
| 20 | Gemini 4 Neon High | $0.0747 | 156.01 | 233.30 | -17.39 |
| 21 ★ | GPT-6.2 Sol Low | $0.0093 | 93.92 | 233.23 | -17.47 |
| 22 ★ | Muse Ember 1.1 xHigh | $0.0070 | 84.05 | 231.97 | -18.73 |
| 23 | Muse Ember 1.1 Max | $0.0081 | 87.13 | 230.53 | -20.17 |
| 24 | Claude Sonnet 5.6 Max | $0.1622 | 176.31 | 230.52 | -20.18 |
| 25 ★ | Muse Ember 1.1 High | $0.0058 | 76.51 | 230.10 | -20.60 |
| 26 | GPT-6.1 Terra Max | $0.0419 | 131.08 | 225.59 | -25.10 |
| 27 | Gemini 4 Neon xHigh | $0.1813 | 170.81 | 221.70 | -28.99 |
| 28 | GPT-6.1 Terra xHigh | $0.0183 | 102.04 | 221.22 | -29.47 |
| 29 | Gemini Helium High | $0.0373 | 120.08 | 218.09 | -32.60 |
| 30 | GPT-6.1 Terra High | $0.0127 | 87.88 | 217.89 | -32.80 |
| 31 | GPT-6.1 Terra Medium | $0.0084 | 72.63 | 214.89 | -35.81 |
| 32 ★ | GPT-6.1 Terra Low | $0.0034 | 40.46 | 209.73 | -40.97 |
| 33 | Gemini Helium Medium | $0.0156 | 81.78 | 205.85 | -44.85 |
| 34 | Gemini 4 Neon Medium | $0.0610 | 121.65 | 205.00 | -45.70 |
| 35 | Claude Fable 5.2 Medium | $0.3317 | 163.62 | 196.50 | -54.19 |
| 36 | Gemini 4 Neon Low | $0.0179 | 73.46 | 193.37 | -57.33 |
| 37 | Gemini Helium Low | $0.0050 | 29.88 | 188.05 | -62.65 |
| 38 | Claude Haiku 5.5 Low | $0.0046 | 26.98 | 187.12 | -63.57 |
| 39 | Claude Fable 5.2 Low | $0.2737 | 144.95 | 183.56 | -67.14 |
| 40 | Claude Fable 5.2 High | $0.7856 | 172.50 | 179.69 | -71.01 |
| 41 | Claude Fable 5.2 xHigh | $1.2998 | 183.97 | 176.16 | -74.54 |
| 42 | Claude Haiku 5.5 Medium | $0.0109 | 37.57 | 172.15 | -78.54 |
| 43 | Gemini 4 Carbon Medium | $0.3752 | 139.55 | 168.77 | -81.93 |
| 44 | Claude Fable 5.2 Max | $2.3251 | 192.92 | 167.77 | -82.92 |
| 45 | Claude Haiku 5.5 xHigh | $0.0302 | 60.48 | 164.78 | -85.92 |
| 46 | Claude Haiku 5.5 High | $0.0194 | 45.69 | 163.18 | -87.52 |
| 47 | Gemini 4 Carbon High | $0.4421 | 137.74 | 162.06 | -88.64 |
| 48 | Claude Haiku 5.5 Max | $0.0515 | 72.90 | 161.29 | -89.41 |
| 49 | Gemini 4 Carbon Low | $0.3942 | 127.39 | 155.13 | -95.57 |
<!-- end:tier-200 -->
