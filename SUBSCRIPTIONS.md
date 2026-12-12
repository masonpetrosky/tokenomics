# Subscription-Adjusted Tokenomics: Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **86 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, shared **$M = 1{,}000$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`, plus `Muse Code Power $50`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Rubin MI draws** as [`analyze.py`](analyze.py) (with no premature `$0.01` cost rounding), combining `Semi-Log`, `Box-Cox Power Law` ($p \in [0, 0.25]$), and `Shifted Log` via **$\text{AIC}_c$ Akaike weights** ([`frontier.py`](frontier.py)) in every draw.

On the `$100/mo` tier (averaging **12.8 Pareto configs** per draw, **13** on point estimates; mean frontier $\text{RMSE} = 53.7$ Elo), mean MI Akaike weights are **Semi-Log `82.4%`**, **Shifted Log `8.9%`**, and **Box-Cox Power Law `8.7%`** (point-estimate weights: `Semi-Log 81.4%`, `Box-Cox Power 9.3%`, `Shifted Log 9.3%`, $R^2 = 0.8769$).

### Per-Model Subscription Subsidy Multiples (Source: **SemiAnalysis** + `GPT-6.3 Astra` 3× Astra Update)

Monthly API value of each plan's usage limit as a multiple of its price ([`data/subscription_subsidies.xlsx`](data/subscription_subsidies.xlsx)):

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.5` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Haiku 5.5` | **46.7×** (`$934`) | **38.4×** (`$3.8K`) | **38.4×** | Pro / Max |
| **Google AI** | `Gemini 4 Neon` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Hydrogen` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.3 Astra` | 1.0× *(not included)* | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.2 Sol` *(+ Sol/Terra/Luna)* | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200 |
| **OpenAI** | `GPT-6.2 Astra` *(+ GPT-6 Astra)* | 1.0× *(not included)* | **17.6×** (`$1.8K`) | **17.7×** (`$3.5K`) | Pro 100 / Pro 200 |
| **Muse Code** | `Muse Wonder` *(+ Ember / Ember 1.1 / Spark)* | **8.1×** (`$121`, `$15` High) | **10.1×** (`$504`, `$50` Power) | **10.1×** | Muse Code High / Power |

> **Scope note:** Effective subscription cost reflects full monthly cap utilization under SemiAnalysis's workload mix; lighter usage scales effective cost proportionally. Plans not including `Fable 5.2` or `Astra` at `$20/mo` fall back to `1.0×` pay-as-you-go API pricing, and Muse plans are priced at `$15`/`$50`.

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity: Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

Because `GPT-6.3 Astra` combines `#1` raw API efficiency with a **`52.8×` / `53.1×` subsidy** (`3×` `GPT-6.2 Astra`) on ChatGPT Pro 100/200, it sweeps **`#1` through `#5`** (`medium`, `high`, `low`, `xhigh`, `max`) on both the `$100/mo` and `$200/mo` tiers — standing as the sole model above the frontier on `$100/mo`, while `Google AI Ultra 20x` (`52.2×`) lifts `Gemini 4 Neon` (`medium`/`high`/`low`) back above the frontier at `#6–#8` on `$200/mo`. On `$20/mo` (where `Astra` and `Fable 5.2` are excluded), `Claude Opus 5.5` (`58.9×`) and `Gemini 4 Neon` (`26.1×`) dominate.

| Tier | Mean MI $\text{AIC}_c$ Weights (RMSE) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | **Semi-Log `73.9%`** / Shifted Log `13.1%` / Box-Cox `13.0%` (`39.4` Elo) | `Claude Opus 5.5` (`58.9×`) and `Gemini 4 Neon` (`26.1×`) sweep the top 8 while `Astra` and `Fable 5.2` are excluded from `$20` plans | **`Claude Opus 5.5 (xhigh)`** (`+77.8 ± 22.6`) | `Opus 5.5 (max)` (`+63.2 ± 10.8`), `Gemini 4 Neon (medium)` (`+46.0 ± 23.2`) |
| **`$100/mo`** | **Semi-Log `82.4%`** / Shifted Log `8.9%` / Box-Cox `8.7%` (`53.7` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#5` (`+22.8` to `+90.7`), the only model sitting above the `$100/mo` frontier | **`GPT-6.3 Astra (medium)`** (`+90.7 ± 23.9`) | `GPT-6.3 Astra (high)` (`+74.3 ± 23.9`), `GPT-6.3 Astra (low)` (`+72.8 ± 25.0`) |
| **`$200/mo`** | **Semi-Log `80.5%`** / Shifted Log `9.8%` / Box-Cox `9.7%` (`52.6` Elo) | `GPT-6.3 Astra` (`53.1×`) sweeps `#1–#5` (`+21.7` to `+89.7`); `Google AI Ultra 20x` (`52.2×`) puts `Gemini 4 Neon` (`medium`/`high`/`low`) positive at `#6–#8` | **`GPT-6.3 Astra (medium)`** (`+89.7 ± 24.5`) | `GPT-6.3 Astra (high)` (`+73.3 ± 24.3`), `GPT-6.3 Astra (low)` (`+71.9 ± 25.7`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | -107.4 | **-96.3** | -78.5 | -9.8 |
| **OpenAI** | 39 | -95.6 | **-97.3** | -92.5 | +90.7 |
| **Google** | 15 | -90.6 | **-100.2** | -98.1 | -25.9 |
| **Muse** | 6 | -101.4 | **-158.0** | -139.0 | -35.3 |

---

## Full Subscription-Adjusted Ranking (All 86 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 86 configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 0 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1347.5 | 1256.5 | **+90.7** | [+44.7, +137.0] | 99.8% | Extrap |
| 2 | +1 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1368.9 | 1294.8 | **+74.3** | [+27.0, +119.2] | 80.9% | Extrap |
| 3 | -1 | **GPT-6.3 Astra** | low | $0.33 | 52.8x | $0.0062 | 1272.5 | 1200.4 | **+72.8** | [+25.8, +121.3] | 100.0% | Extrap |
| 4 | +5 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1374.3 | 1314.8 | **+60.2** | [+6.8, +105.0] | 59.8% | Extrap |
| 5 | +8 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1362.2 | **+22.8** | [-23.3, +52.0] | 57.2% | Obs |
| 6 | +10 | **Claude Haiku 5.5** | low | $0.0218 | 38.4x | $0.0006 | 1038.1 | 1047.4 | **-9.8** | [-59.7, +33.6] | 91.8% | Extrap |
| 7 | +25 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1349.9 | 1363.8 | **-13.5** | [-77.7, +38.9] | 6.8% | Interp |
| 8 | -3 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1372.1 | 1396.1 | **-22.9** | [-81.2, +23.1] | 22.7% | Extrap |
| 9 | +2 | **GPT-6 Luna** | low | $0.0100 | 21.8x | $0.0005 | 1009 | 1033.0 | **-24.0** | [-69.6, +10.9] | 84.4% | Obs |
| 10 | -3 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1382.8 | 1408.0 | **-24.3** | [-86.0, +15.5] | 33.2% | Extrap |
| 11 | +1 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1280.5 | 1307.4 | **-25.9** | [-83.3, +27.0] | 0.3% | Extrap |
| 12 | -8 | **Muse Ember 1.1** | max | $0.0300 | 10.1x | $0.0030 | 1118 | 1153.3 | **-35.3** | [-64.1, -12.9] | 92.7% | Obs |
| 13 | -7 | **Muse Ember** | max | $0.0200 | 10.1x | $0.0020 | 1089 | 1127.1 | **-38.1** | [-70.4, -15.0] | 65.1% | Obs |
| 14 | +4 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1307.3 | 1346.9 | **-38.8** | [-102.2, +18.2] | 0.2% | Extrap |
| 15 | +31 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1401.2 | **-40.2** | [-91.6, -7.2] | 0.0% | Obs |
| 16 | -8 | **Muse Ember** | xhigh | $0.0174 | 10.1x | $0.0017 | 1078.3 | 1117.7 | **-40.3** | [-98.3, +2.4] | 61.4% | Extrap |
| 17 | +26 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1323.4 | **-40.4** | [-79.5, -14.6] | 0.0% | Obs |
| 18 | -1 | **Gemini 4 Neon** | low | $0.42 | 26.1x | $0.0160 | 1221.5 | 1262.5 | **-40.6** | [-100.9, +15.2] | 1.6% | Extrap |
| 19 | +23 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1261.6 | 1303.2 | **-41.2** | [-102.1, +12.9] | 0.2% | Extrap |
| 20 | -10 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1414.9 | 1458.9 | **-43.5** | [-99.5, -6.2] | 77.6% | Extrap |
| 21 | -6 | **GPT-6 Luna** | medium | $0.0300 | 21.8x | $0.0014 | 1058 | 1103.7 | **-45.7** | [-81.1, -20.7] | 68.0% | Obs |
| 22 | +25 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1379.6 | 1426.1 | **-46.2** | [-110.1, +6.3] | 22.0% | Extrap |
| 23 | +12 | **Claude Haiku 5.5** | medium | $0.0711 | 38.4x | $0.0019 | 1070.2 | 1122.8 | **-53.9** | [-108.2, -12.6] | 39.8% | Extrap |
| 24 | +26 | **Claude Opus 5.5** | low | $0.76 | 57.3x | $0.0132 | 1191.9 | 1250.1 | **-56.8** | [-115.6, +2.2] | 0.7% | Extrap |
| 25 | +2 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1378.9 | **-60.9** | [-108.4, -30.4] | 0.0% | Obs |
| 26 | -7 | **GPT-6.1 Terra** | high | $0.28 | 21.8x | $0.0130 | 1187.2 | 1248.9 | **-61.7** | [-112.9, -13.9] | 0.7% | Interp |
| 27 | -7 | **GPT-6.1 Terra** | low | $0.0848 | 21.8x | $0.0039 | 1107.8 | 1171.7 | **-63.6** | [-119.5, -12.4] | 32.7% | Extrap |
| 28 | -2 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1249.9 | 1314.5 | **-64.1** | [-124.2, -6.7] | 0.1% | Extrap |
| 29 | -8 | **GPT-6.1 Terra** | medium | $0.19 | 21.8x | $0.0087 | 1156 | 1222.7 | **-66.7** | [-94.2, -45.7] | 6.9% | Obs |
| 30 | -7 | **GPT-6 Luna** | high | $0.0504 | 21.8x | $0.0023 | 1069.4 | 1137.4 | **-68.3** | [-117.3, -20.0] | 14.6% | Interp |
| 31 | -1 | **Gemini 4 Hydrogen** | medium | $0.44 | 26.1x | $0.0167 | 1196.3 | 1264.9 | **-68.5** | [-123.1, -13.4] | 0.1% | Extrap |
| 32 | -18 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1414.9 | 1488.0 | **-71.0** | [-143.4, -24.0] | 48.7% | Extrap |
| 33 | +12 | **Claude Haiku 5.5** | high | $0.15 | 38.4x | $0.0039 | 1097 | 1170.9 | **-73.9** | [-101.1, -52.9] | 0.0% | Obs |
| 34 | -10 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0195 | 1199.6 | 1274.6 | **-74.3** | [-124.9, -23.9] | 0.1% | Interp |
| 35 | +16 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1288.0 | **-76.0** | [-110.1, -51.7] | 0.0% | Obs |
| 36 | +3 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1345.3 | **-79.3** | [-121.3, -51.5] | 0.0% | Obs |
| 37 | -8 | **GPT-6 Luna** | xhigh | $0.0681 | 21.8x | $0.0031 | 1077.0 | 1157.2 | **-80.1** | [-134.6, -29.9] | 8.7% | Interp |
| 38 | +10 | **Claude Haiku 5.5** | xhigh | $0.25 | 38.4x | $0.0065 | 1123.8 | 1204.2 | **-81.1** | [-132.0, -31.1] | 20.9% | Extrap |
| 39 | -8 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1279.7 | **-81.7** | [-114.7, -57.8] | 0.0% | Obs |
| 40 | +13 | **Claude Sonnet 5.5** | medium | $0.51 | 42.1x | $0.0122 | 1158.4 | 1244.8 | **-85.1** | [-140.4, -29.1] | 0.5% | Extrap |
| 41 | -8 | **GPT-6 Luna** | max | $0.10 | 21.8x | $0.0046 | 1096 | 1181.3 | **-85.3** | [-112.3, -64.7] | 0.0% | Obs |
| 42 | +14 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1253.1 | 1339.5 | **-85.7** | [-150.6, -30.9] | 0.0% | Interp |
| 43 | -9 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1214.9 | 1302.7 | **-88.0** | [-137.3, -39.7] | 0.1% | Interp |
| 44 | +10 | **Claude Sonnet 5.5** | low | $0.35 | 42.1x | $0.0083 | 1131.6 | 1220.0 | **-88.1** | [-141.9, -35.3] | 6.8% | Extrap |
| 45 | -23 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1521.6 | **-90.6** | [-167.6, -46.7] | 63.3% | Obs |
| 46 | -8 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1327.9 | **-90.9** | [-130.4, -64.4] | 0.0% | Obs |
| 47 | -10 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1223.3 | 1314.7 | **-91.0** | [-145.5, -38.3] | 0.0% | Interp |
| 48 | -12 | **GPT-6.1 Sol** | low | $0.22 | 21.8x | $0.0101 | 1139.1 | 1232.0 | **-92.5** | [-145.9, -36.9] | 2.7% | Extrap |
| 49 | -5 | **Gemini 4 Hydrogen** | low | $0.22 | 26.1x | $0.0083 | 1121.3 | 1219.4 | **-98.1** | [-161.0, -35.2] | 4.9% | Extrap |
| 50 | -9 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1339.4 | **-103.4** | [-144.6, -76.2] | 0.0% | Obs |
| 51 | +8 | **Claude Haiku 5.5** | max | $0.43 | 38.4x | $0.0111 | 1134.5 | 1238.3 | **-103.8** | [-160.6, -48.9] | 1.7% | Extrap |
| 52 | -3 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1227 | 1331.6 | **-104.6** | [-144.8, -77.9] | 0.0% | Obs |
| 53 | +16 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1390.1 | **-114.1** | [-163.5, -82.4] | 0.0% | Obs |
| 54 | -2 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 21.8x | $0.0116 | 1113.1 | 1240.8 | **-127.4** | [-187.8, -71.6] | 0.3% | Extrap |
| 55 | -30 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1441.0 | **-132.0** | [-192.7, -96.0] | 0.0% | Obs |
| 56 | -1 | **GPT-6 Luna** | non-reasoning | $0.0494 | 21.8x | $0.0023 | 1003.6 | 1136.2 | **-132.3** | [-186.4, -79.2] | 0.0% | Extrap |
| 57 | +5 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0566 | 1210.9 | 1342.9 | **-132.6** | [-196.2, -74.9] | 0.0% | Extrap |
| 58 | -30 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1298.3 | 1431.5 | **-133.4** | [-208.8, -73.2] | 0.0% | Extrap |
| 59 | -2 | **GPT-6.2 Sol** | medium | $0.52 | 21.8x | $0.0236 | 1152.2 | 1287.1 | **-134.4** | [-190.7, -81.2] | 0.0% | Extrap |
| 60 | -2 | **GPT-6.2 Sol** | high | $0.68 | 21.8x | $0.0314 | 1168.3 | 1306.0 | **-137.8** | [-191.0, -85.9] | 0.0% | Extrap |
| 61 | -1 | **GPT-6.2 Sol** | xhigh | $0.78 | 21.8x | $0.0359 | 1173.6 | 1313.9 | **-140.4** | [-202.2, -82.0] | 0.0% | Extrap |
| 62 | -1 | **GPT-6.2 Sol** | low | $0.24 | 21.8x | $0.0112 | 1093.3 | 1240.0 | **-146.3** | [-205.8, -90.3] | 0.1% | Extrap |
| 63 | -23 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1276.8 | 1437.1 | **-159.9** | [-238.4, -99.2] | 0.0% | Extrap |
| 64 | +3 | **GPT-6.2 Sol** | max | $1.17 | 21.8x | $0.0537 | 1179 | 1340.0 | **-161.0** | [-202.3, -133.7] | 0.0% | Obs |
| 65 | -1 | **GPT-6.2 Astra** | high | $1.98 | 17.6x | $0.1124 | 1220.3 | 1388.5 | **-168.4** | [-234.2, -109.6] | 0.0% | Extrap |
| 66 | -1 | **GPT-6.2 Astra** | xhigh | $2.36 | 17.6x | $0.1344 | 1231.0 | 1399.2 | **-168.5** | [-237.0, -106.2] | 0.0% | Extrap |
| 67 | -4 | **GPT-6.2 Astra** | medium | $1.58 | 17.6x | $0.0899 | 1204.2 | 1373.7 | **-169.0** | [-236.6, -111.0] | 0.0% | Extrap |
| 68 | 0 | **GPT-6 Astra** | high | $3.77 | 17.6x | $0.2141 | 1259.3 | 1429.2 | **-170.3** | [-241.9, -107.0] | 0.0% | Extrap |
| 69 | +1 | **GPT-6 Astra** | medium | $3.22 | 17.6x | $0.1832 | 1243.2 | 1419.0 | **-175.4** | [-249.7, -112.6] | 0.0% | Extrap |
| 70 | -4 | **GPT-6.2 Astra** | low | $0.70 | 17.6x | $0.0397 | 1145.3 | 1321.3 | **-175.7** | [-237.9, -118.1] | 0.0% | Extrap |
| 71 | 0 | **GPT-6 Astra** | xhigh | $4.21 | 17.6x | $0.2392 | 1259.3 | 1436.6 | **-176.4** | [-256.7, -110.9] | 0.0% | Extrap |
| 72 | +7 | **Gemini 3.8 Flash** | medium | $0.76 | 26.1x | $0.0292 | 1119.6 | 1300.3 | **-180.7** | [-241.4, -125.7] | 0.0% | Extrap |
| 73 | +9 | **Gemini 3.8 Flash** | high | $0.87 | 26.1x | $0.0333 | 1125 | 1309.2 | **-184.2** | [-221.5, -159.1] | 0.0% | Obs |
| 74 | -2 | **GPT-6 Astra** | low | $1.78 | 17.6x | $0.1011 | 1195.0 | 1380.7 | **-184.8** | [-250.8, -124.2] | 0.0% | Extrap |
| 75 | +6 | **GPT-6 Sol** | max | $2.02 | 21.8x | $0.0927 | 1183 | 1375.2 | **-192.2** | [-239.4, -162.1] | 0.0% | Obs |
| 76 | +10 | **Claude Opus 5** | max | $6.68 | 57.3x | $0.1166 | 1197 | 1390.1 | **-193.1** | [-242.5, -161.4] | 0.0% | Obs |
| 77 | -2 | **GPT-6.2 Astra** | max | $3.60 | 17.6x | $0.2045 | 1231 | 1426.4 | **-195.4** | [-252.9, -160.8] | 0.0% | Obs |
| 78 | +2 | **GPT-6 Astra** | max | $6.84 | 17.6x | $0.3886 | 1270 | 1467.9 | **-197.9** | [-263.4, -159.2] | 0.0% | Obs |
| 79 | -6 | **Claude Fable 5.1** | high | $5.57 | 12.3x | $0.4526 | 1267.3 | 1478.6 | **-211.4** | [-293.6, -145.3] | 0.0% | Extrap |
| 80 | -6 | **Claude Fable 5.1** | medium | $4.22 | 12.3x | $0.3431 | 1245.8 | 1460.4 | **-214.0** | [-295.2, -151.1] | 0.0% | Extrap |
| 81 | -4 | **Claude Fable 5.1** | xhigh | $7.75 | 12.3x | $0.6302 | 1283.4 | 1499.6 | **-215.6** | [-304.8, -151.1] | 0.0% | Extrap |
| 82 | -4 | **Claude Fable 5.1** | low | $3.46 | 12.3x | $0.2813 | 1224.4 | 1447.6 | **-221.8** | [-300.0, -156.4] | 0.0% | Extrap |
| 83 | 0 | **Claude Fable 5.1** | max | $9.13 | 12.3x | $0.7423 | 1278 | 1509.7 | **-231.7** | [-305.3, -188.6] | 0.0% | Obs |
| 84 | -8 | **Muse Spark 1.3** | max | $0.63 | 10.1x | $0.0624 | 1112 | 1349.7 | **-237.7** | [-280.8, -209.6] | 0.0% | Obs |
| 85 | -1 | **Muse Wonder** | high | $1.25 | 10.1x | $0.1242 | 1100.9 | 1394.7 | **-294.6** | [-363.0, -234.8] | 0.0% | Extrap |
| 86 | -1 | **Muse Wonder** | max | $1.84 | 10.1x | $0.1822 | 1117 | 1418.9 | **-301.9** | [-357.6, -267.7] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
