# Subscription-Adjusted Tokenomics: Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **86 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*, plus `GPT-6.3 Astra` at `3×` the `GPT-6.2 Astra` OpenAI subsidy) using full floating-point costs, shared **$M = 1{,}000$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`, plus `Muse Code Power $50`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Subscription Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Rubin MI draws** as [`analyze.py`](analyze.py) (with no premature `$0.01` cost rounding), combining `Semi-Log`, `Box-Cox Power Law`, and `Shifted Log` via **$\text{AIC}_c$ Akaike weights** ([`frontier.py`](frontier.py)) in every draw.

On the `$100/mo` tier (averaging **12.8 Pareto configs** per draw, **13** on point estimates; mean frontier $\text{RMSE} = 45.2$ Elo), mean MI Akaike weights are **Box-Cox Saturating Power `56.7%`**, **Semi-Log `39.2%`**, and **Shifted Log `4.1%`** (point-estimate weights: `Saturating Power 88.5%`, `Semi-Log 10.4%`, `Shifted Log 1.2%`, $R^2 = 0.9366$ for Saturating Power).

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

Because `GPT-6.3 Astra` combines `#1` raw API efficiency with a **`52.8×` / `53.1×` subsidy** (`3×` `GPT-6.2 Astra`) on ChatGPT Pro 100/200, it sweeps **`#1` through `#4`** on both the `$100/mo` and `$200/mo` tiers — pushing every `Claude Opus 5.5`, `Claude Fable 5.2`, and `Gemini 4 Neon` configuration below the frontier curve at those tiers. On `$20/mo` (where `Astra` and `Fable 5.2` are excluded), `Claude Opus 5.5` (`58.9×`), `Claude Haiku 5.5` (`46.7×`), and `Gemini 4 Neon` (`26.1×`) still dominate.

| Tier | Mean MI $\text{AIC}_c$ Weights (RMSE) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | **Sat. Power `82.9%`** / Semi-Log `14.7%` / Shifted Log `2.4%` (`30.6` Elo) | `Claude Opus 5.5` (`58.9×`) and `Haiku 5.5` (`46.7×`) dominate while `Astra` and `Fable 5.2` are excluded from `$20` plans | **`Claude Opus 5.5 (xhigh)`** (`+57.2 ± 22.7`) | `Opus 5.5 (max)` (`+44.1 ± 9.7`), `Claude Haiku 5.5 (low)` (`+38.2 ± 14.6`) |
| **`$100/mo`** | **Sat. Power `56.7%`** / Semi-Log `39.2%` / Shifted Log `4.1%` (`45.2` Elo) | `GPT-6.3 Astra` (`52.8×`) sweeps `#1–#4` (`+43.7` to `+71.0`) and `#6` (`max`, `+12.7`), leaving only `Haiku 5.5 (low)` and `GPT-6 Luna (low)` also positive | **`GPT-6.3 Astra (medium)`** (`+71.0 ± 24.9`) | `GPT-6.3 Astra (high)` (`+56.2 ± 22.7`), `GPT-6.3 Astra (low)` (`+55.8 ± 25.4`) |
| **`$200/mo`** | **Sat. Power `62.5%`** / Semi-Log `33.6%` / Shifted Log `3.9%` (`43.8` Elo) | Even with `Google AI Ultra 20x` doubling `Neon` to `52.2×`, `GPT-6.3 Astra` (`53.1×`) still sweeps `#1–#4` by >40 Elo | **`GPT-6.3 Astra (medium)`** (`+69.7 ± 25.3`) | `GPT-6.3 Astra (high)` (`+54.9 ± 22.8`), `GPT-6.3 Astra (low)` (`+54.6 ± 26.0`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | -107.4 | **-97.7** | -91.2 | +15.1 |
| **OpenAI** | 39 | -96.1 | **-107.1** | -111.9 | +71.0 |
| **Google** | 15 | -91.3 | **-111.5** | -116.8 | -42.8 |
| **Muse** | 6 | -101.6 | **-163.4** | -147.8 | -42.3 |

---

## Full Subscription-Adjusted Ranking (All 86 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 86 configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 0 | **GPT-6.3 Astra** | medium | $0.78 | 52.8x | $0.0147 | 1347.5 | 1276.2 | **+71.0** | [+25.8, +121.0] | 99.8% | Extrap |
| 2 | +1 | **GPT-6.3 Astra** | high | $1.41 | 52.8x | $0.0267 | 1368.9 | 1313.0 | **+56.2** | [+15.8, +105.5] | 80.9% | Extrap |
| 3 | -1 | **GPT-6.3 Astra** | low | $0.33 | 52.8x | $0.0062 | 1272.5 | 1217.4 | **+55.8** | [+8.0, +105.3] | 100.0% | Extrap |
| 4 | +5 | **GPT-6.3 Astra** | xhigh | $1.92 | 52.8x | $0.0364 | 1374.3 | 1331.3 | **+43.7** | [+1.6, +88.9] | 59.8% | Extrap |
| 5 | +11 | **Claude Haiku 5.5** | low | $0.0218 | 38.4x | $0.0006 | 1038.1 | 1022.4 | **+15.1** | [-29.9, +47.0] | 91.8% | Extrap |
| 6 | +7 | **GPT-6.3 Astra** | max | $4.00 | 52.8x | $0.0758 | 1385 | 1372.3 | **+12.7** | [-23.2, +42.9] | 57.2% | Obs |
| 7 | +4 | **GPT-6 Luna** | low | $0.0100 | 21.8x | $0.0005 | 1009 | 999.8 | **+9.2** | [-49.4, +49.3] | 84.4% | Obs |
| 8 | +24 | **Claude Opus 5.5** | xhigh | $4.47 | 57.3x | $0.0781 | 1349.9 | 1373.5 | **-23.2** | [-79.8, +28.2] | 6.8% | Interp |
| 9 | -2 | **Claude Fable 5.2** | medium | $1.88 | 12.3x | $0.1525 | 1382.8 | 1409.2 | **-25.5** | [-81.6, +12.4] | 33.2% | Extrap |
| 10 | -5 | **Claude Fable 5.2** | low | $1.56 | 12.3x | $0.1267 | 1372.1 | 1399.8 | **-26.6** | [-79.4, +16.7] | 22.7% | Extrap |
| 11 | -1 | **Claude Fable 5.2** | high | $4.14 | 12.3x | $0.3368 | 1414.9 | 1447.8 | **-32.4** | [-85.8, -1.7] | 77.6% | Extrap |
| 12 | -4 | **Muse Ember** | xhigh | $0.0174 | 10.1x | $0.0017 | 1078.3 | 1119.7 | **-42.3** | [-102.2, +4.0] | 61.4% | Extrap |
| 13 | -1 | **Gemini 4 Neon** | medium | $0.84 | 26.1x | $0.0323 | 1280.5 | 1324.3 | **-42.8** | [-99.7, +13.9] | 0.3% | Extrap |
| 14 | -8 | **Muse Ember** | max | $0.0200 | 10.1x | $0.0020 | 1089 | 1131.9 | **-42.9** | [-76.9, -15.1] | 65.1% | Obs |
| 15 | +31 | **Claude Opus 5.5** | max | $7.93 | 57.3x | $0.1384 | 1361 | 1403.9 | **-42.9** | [-88.6, -14.4] | 0.0% | Obs |
| 16 | -1 | **GPT-6 Luna** | medium | $0.0300 | 21.8x | $0.0014 | 1058 | 1101.5 | **-43.5** | [-80.3, -19.2] | 68.0% | Obs |
| 17 | +30 | **GPT-6.3 Astra** | persistent | $10.94 | 52.8x | $0.2072 | 1379.6 | 1423.6 | **-43.7** | [-106.8, +3.2] | 22.0% | Extrap |
| 18 | -14 | **Muse Ember 1.1** | max | $0.0300 | 10.1x | $0.0030 | 1118 | 1164.0 | **-46.0** | [-80.0, -15.4] | 92.7% | Obs |
| 19 | -1 | **Gemini 4 Neon** | high | $1.56 | 26.1x | $0.0598 | 1307.3 | 1359.2 | **-51.0** | [-108.2, +4.8] | 0.2% | Extrap |
| 20 | -6 | **Claude Fable 5.2** | xhigh | $6.47 | 12.3x | $0.5263 | 1414.9 | 1468.8 | **-51.7** | [-126.8, -9.9] | 48.7% | Extrap |
| 21 | +22 | **Claude Opus 5.5** | high | $2.38 | 57.3x | $0.0415 | 1283 | 1338.9 | **-55.9** | [-88.7, -24.5] | 0.0% | Obs |
| 22 | +13 | **Claude Haiku 5.5** | medium | $0.0711 | 38.4x | $0.0019 | 1070.2 | 1126.3 | **-57.3** | [-120.2, -11.9] | 39.8% | Extrap |
| 23 | +19 | **Claude Opus 5.5** | medium | $1.74 | 57.3x | $0.0303 | 1261.6 | 1320.6 | **-58.6** | [-113.0, -2.7] | 0.2% | Extrap |
| 24 | -7 | **Gemini 4 Neon** | low | $0.42 | 26.1x | $0.0160 | 1221.5 | 1282.0 | **-60.1** | [-122.3, +0.1] | 1.6% | Extrap |
| 25 | -4 | **Claude Fable 5.2** | max | $10.99 | 12.3x | $0.8935 | 1431 | 1492.6 | **-61.6** | [-151.6, -12.3] | 63.3% | Obs |
| 26 | 0 | **Gemini 4 Neon** | xhigh | $2.56 | 26.1x | $0.0981 | 1318 | 1386.1 | **-68.1** | [-106.9, -38.1] | 0.0% | Obs |
| 27 | -4 | **GPT-6 Luna** | high | $0.0504 | 21.8x | $0.0023 | 1069.4 | 1144.5 | **-75.4** | [-131.6, -21.7] | 14.6% | Interp |
| 28 | +22 | **Claude Opus 5.5** | low | $0.76 | 57.3x | $0.0132 | 1191.9 | 1269.7 | **-76.5** | [-136.9, -15.4] | 0.7% | Extrap |
| 29 | -9 | **GPT-6.1 Terra** | low | $0.0848 | 21.8x | $0.0039 | 1107.8 | 1185.5 | **-77.4** | [-140.6, -22.8] | 32.7% | Extrap |
| 30 | -3 | **Gemini 4 Hydrogen** | high | $0.94 | 26.1x | $0.0361 | 1249.9 | 1330.9 | **-80.4** | [-139.5, -19.7] | 0.1% | Extrap |
| 31 | -12 | **GPT-6.1 Terra** | high | $0.28 | 21.8x | $0.0130 | 1187.2 | 1268.5 | **-81.3** | [-134.2, -27.9] | 0.7% | Interp |
| 32 | -10 | **GPT-6.1 Terra** | medium | $0.19 | 21.8x | $0.0087 | 1156 | 1241.8 | **-85.8** | [-121.0, -52.1] | 6.9% | Obs |
| 33 | +12 | **Claude Haiku 5.5** | high | $0.15 | 38.4x | $0.0039 | 1097 | 1184.8 | **-87.8** | [-122.8, -55.5] | 0.0% | Obs |
| 34 | -4 | **Gemini 4 Hydrogen** | medium | $0.44 | 26.1x | $0.0167 | 1196.3 | 1284.4 | **-88.0** | [-147.2, -27.0] | 0.1% | Extrap |
| 35 | -6 | **GPT-6 Luna** | xhigh | $0.0681 | 21.8x | $0.0031 | 1077.0 | 1168.6 | **-91.5** | [-150.2, -36.8] | 8.7% | Interp |
| 36 | +3 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 26.1x | $0.0582 | 1266 | 1357.9 | **-91.9** | [-126.4, -60.4] | 0.0% | Obs |
| 37 | -13 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0195 | 1199.6 | 1293.8 | **-93.5** | [-146.5, -40.5] | 0.1% | Interp |
| 38 | +13 | **Claude Sonnet 5.5** | high | $1.01 | 42.1x | $0.0240 | 1212 | 1306.6 | **-94.6** | [-127.0, -62.0] | 0.0% | Obs |
| 39 | +9 | **Claude Haiku 5.5** | xhigh | $0.25 | 38.4x | $0.0065 | 1123.8 | 1222.1 | **-98.9** | [-157.0, -40.4] | 20.9% | Extrap |
| 40 | +16 | **Claude Sonnet 5.5** | xhigh | $2.24 | 42.1x | $0.0533 | 1253.1 | 1352.8 | **-99.0** | [-158.1, -46.3] | 0.0% | Interp |
| 41 | -8 | **GPT-6 Luna** | max | $0.10 | 21.8x | $0.0046 | 1096 | 1196.7 | **-100.7** | [-136.2, -67.6] | 0.0% | Obs |
| 42 | -11 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1298.8 | **-100.8** | [-132.6, -67.8] | 0.0% | Obs |
| 43 | +10 | **Claude Sonnet 5.5** | medium | $0.51 | 42.1x | $0.0122 | 1158.4 | 1264.4 | **-104.8** | [-162.3, -43.6] | 0.5% | Extrap |
| 44 | -10 | **GPT-6.1 Sol** | high | $0.66 | 21.8x | $0.0303 | 1214.9 | 1320.1 | **-105.4** | [-155.0, -50.6] | 0.1% | Interp |
| 45 | -7 | **GPT-6.1 Terra** | max | $0.97 | 21.8x | $0.0445 | 1237 | 1342.8 | **-105.8** | [-139.3, -74.2] | 0.0% | Obs |
| 46 | +8 | **Claude Sonnet 5.5** | low | $0.35 | 42.1x | $0.0083 | 1131.6 | 1238.8 | **-107.0** | [-164.5, -47.1] | 6.8% | Extrap |
| 47 | -10 | **GPT-6.1 Sol** | xhigh | $0.80 | 21.8x | $0.0365 | 1223.3 | 1331.0 | **-107.3** | [-161.1, -52.1] | 0.0% | Interp |
| 48 | -12 | **GPT-6.1 Sol** | low | $0.22 | 21.8x | $0.0101 | 1139.1 | 1251.4 | **-111.9** | [-173.4, -50.8] | 2.7% | Extrap |
| 49 | -5 | **Gemini 4 Hydrogen** | low | $0.22 | 26.1x | $0.0083 | 1121.3 | 1238.2 | **-116.8** | [-185.6, -49.0] | 4.9% | Extrap |
| 50 | -9 | **GPT-6.1 Sol** | max | $1.16 | 21.8x | $0.0532 | 1236 | 1352.9 | **-116.9** | [-150.8, -85.7] | 0.0% | Obs |
| 51 | -2 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1227 | 1346.0 | **-119.0** | [-152.4, -87.5] | 0.0% | Obs |
| 52 | +17 | **Claude Sonnet 5.5** | max | $4.91 | 42.1x | $0.1166 | 1276 | 1395.1 | **-119.1** | [-161.6, -90.0] | 0.0% | Obs |
| 53 | +6 | **Claude Haiku 5.5** | max | $0.43 | 38.4x | $0.0111 | 1134.5 | 1257.9 | **-123.4** | [-182.4, -58.1] | 1.7% | Extrap |
| 54 | -29 | **Gemini 4 Carbon** | high | $2.23 | 8.7x | $0.2563 | 1309 | 1434.7 | **-125.7** | [-184.3, -96.0] | 0.0% | Obs |
| 55 | -27 | **Gemini 4 Carbon** | medium | $1.92 | 8.7x | $0.2209 | 1298.3 | 1427.5 | **-129.3** | [-203.6, -74.0] | 0.0% | Extrap |
| 56 | -1 | **GPT-6 Luna** | non-reasoning | $0.0494 | 21.8x | $0.0023 | 1003.6 | 1143.0 | **-139.2** | [-198.6, -81.4] | 0.0% | Extrap |
| 57 | +5 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0566 | 1210.9 | 1355.8 | **-145.4** | [-205.7, -87.8] | 0.0% | Extrap |
| 58 | -6 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 21.8x | $0.0116 | 1113.1 | 1260.4 | **-147.0** | [-209.7, -87.5] | 0.3% | Extrap |
| 59 | -2 | **GPT-6.2 Sol** | medium | $0.52 | 21.8x | $0.0236 | 1152.2 | 1305.6 | **-152.9** | [-208.3, -98.0] | 0.0% | Extrap |
| 60 | -20 | **Gemini 4 Carbon** | low | $2.08 | 8.7x | $0.2391 | 1276.8 | 1431.6 | **-154.4** | [-230.6, -97.4] | 0.0% | Extrap |
| 61 | -3 | **GPT-6.2 Sol** | high | $0.68 | 21.8x | $0.0314 | 1168.3 | 1323.1 | **-154.9** | [-204.5, -100.8] | 0.0% | Extrap |
| 62 | -2 | **GPT-6.2 Sol** | xhigh | $0.78 | 21.8x | $0.0359 | 1173.6 | 1330.2 | **-156.8** | [-212.8, -101.1] | 0.0% | Extrap |
| 63 | -2 | **GPT-6.2 Sol** | low | $0.24 | 21.8x | $0.0112 | 1093.3 | 1259.6 | **-165.9** | [-228.8, -107.9] | 0.1% | Extrap |
| 64 | +2 | **GPT-6 Astra** | high | $3.77 | 17.6x | $0.2141 | 1259.3 | 1425.7 | **-166.7** | [-235.1, -109.3] | 0.0% | Extrap |
| 65 | +6 | **GPT-6 Astra** | xhigh | $4.21 | 17.6x | $0.2392 | 1259.3 | 1431.3 | **-171.2** | [-249.0, -111.1] | 0.0% | Extrap |
| 66 | -1 | **GPT-6.2 Astra** | xhigh | $2.36 | 17.6x | $0.1344 | 1231.0 | 1402.3 | **-171.6** | [-232.7, -112.7] | 0.0% | Extrap |
| 67 | -3 | **GPT-6.2 Astra** | high | $1.98 | 17.6x | $0.1124 | 1220.3 | 1393.9 | **-173.7** | [-234.1, -118.8] | 0.0% | Extrap |
| 68 | +2 | **GPT-6 Astra** | medium | $3.22 | 17.6x | $0.1832 | 1243.2 | 1417.9 | **-174.2** | [-243.4, -117.2] | 0.0% | Extrap |
| 69 | -1 | **GPT-6.2 Sol** | max | $1.17 | 21.8x | $0.0537 | 1179 | 1353.3 | **-174.3** | [-208.4, -143.1] | 0.0% | Obs |
| 70 | -7 | **GPT-6.2 Astra** | medium | $1.58 | 17.6x | $0.0899 | 1204.2 | 1381.8 | **-177.0** | [-236.1, -123.3] | 0.0% | Extrap |
| 71 | +8 | **GPT-6 Astra** | max | $6.84 | 17.6x | $0.3886 | 1270 | 1454.6 | **-184.6** | [-253.5, -150.4] | 0.0% | Obs |
| 72 | -5 | **GPT-6.2 Astra** | low | $0.70 | 17.6x | $0.0397 | 1145.3 | 1336.9 | **-191.3** | [-251.1, -134.0] | 0.0% | Extrap |
| 73 | -1 | **GPT-6 Astra** | low | $1.78 | 17.6x | $0.1011 | 1195.0 | 1387.5 | **-191.6** | [-252.9, -135.9] | 0.0% | Extrap |
| 74 | +1 | **GPT-6.2 Astra** | max | $3.60 | 17.6x | $0.2045 | 1231 | 1423.6 | **-192.6** | [-245.8, -163.8] | 0.0% | Obs |
| 75 | +1 | **Claude Fable 5.1** | xhigh | $7.75 | 12.3x | $0.6302 | 1283.4 | 1477.3 | **-193.3** | [-288.4, -129.1] | 0.0% | Extrap |
| 76 | -3 | **Claude Fable 5.1** | high | $5.57 | 12.3x | $0.4526 | 1267.3 | 1462.3 | **-195.1** | [-277.8, -136.0] | 0.0% | Extrap |
| 77 | +9 | **Claude Opus 5** | max | $6.68 | 57.3x | $0.1166 | 1197 | 1395.1 | **-198.1** | [-240.5, -169.0] | 0.0% | Obs |
| 78 | +2 | **Gemini 3.8 Flash** | medium | $0.76 | 26.1x | $0.0292 | 1119.6 | 1317.9 | **-198.3** | [-257.0, -138.5] | 0.0% | Extrap |
| 79 | +2 | **GPT-6 Sol** | max | $2.02 | 21.8x | $0.0927 | 1183 | 1383.0 | **-200.0** | [-238.0, -169.8] | 0.0% | Obs |
| 80 | +2 | **Gemini 3.8 Flash** | high | $0.87 | 26.1x | $0.0333 | 1125 | 1326.1 | **-201.1** | [-233.6, -169.0] | 0.0% | Obs |
| 81 | -7 | **Claude Fable 5.1** | medium | $4.22 | 12.3x | $0.3431 | 1245.8 | 1449.1 | **-202.7** | [-282.2, -145.7] | 0.0% | Extrap |
| 82 | +1 | **Claude Fable 5.1** | max | $9.13 | 12.3x | $0.7423 | 1278 | 1484.4 | **-206.4** | [-291.5, -161.9] | 0.0% | Obs |
| 83 | -5 | **Claude Fable 5.1** | low | $3.46 | 12.3x | $0.2813 | 1224.4 | 1439.6 | **-213.9** | [-291.7, -154.0] | 0.0% | Extrap |
| 84 | -7 | **Muse Spark 1.3** | max | $0.63 | 10.1x | $0.0624 | 1112 | 1361.7 | **-249.7** | [-283.9, -218.4] | 0.0% | Obs |
| 85 | -1 | **Muse Wonder** | high | $1.25 | 10.1x | $0.1242 | 1100.9 | 1398.7 | **-298.7** | [-361.2, -243.4] | 0.0% | Extrap |
| 86 | -1 | **Muse Wonder** | max | $1.84 | 10.1x | $0.1822 | 1117 | 1417.8 | **-300.8** | [-351.9, -272.1] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
