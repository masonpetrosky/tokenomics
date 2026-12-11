# Subscription-Adjusted Tokenomics: Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **80 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*) using full floating-point costs, shared **$M = 1{,}000$ Rubin Multiple Imputation draws**, and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, inspect 95% MI CIs & `P(Pareto)`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`, plus `Muse Code Power $50`) and defining each model's **Effective Subscription Cost** (representing the 100% monthly cap-utilization lower bound) as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{SemiAnalysis Subsidy Multiple}}$$

each subscription tier is evaluated across the **exact same $M = 1{,}000$ correlated Rubin MI draws** as [`analyze.py`](analyze.py) (with no premature `$0.01` cost rounding), combining `Semi-Log`, `Box-Cox Power Law`, and `Shifted Log` via **$\text{AIC}_c$ Akaike weights** ([`frontier.py`](frontier.py)) in every draw.

On the `$100/mo` tier (averaging **17.9 Pareto configs** per draw, **21** on point estimates; mean frontier $\text{RMSE} = 20.9$ Elo), mean MI Akaike weights are **Semi-Log `50.2%`**, **Shifted Log `27.1%`**, and **Box-Cox Power Law `22.7%`** (point-estimate weights: `Semi-Log 44.8%`, `Shifted Log 42.6%`, `Power Law 12.7%`, $R^2 = 0.975$).

### Per-Model Subscription Subsidy Multiples (Source: **SemiAnalysis**)

Monthly API value of each plan's usage limit as a multiple of its price ([`data/subscription_subsidies.xlsx`](data/subscription_subsidies.xlsx)):

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | SemiAnalysis Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.5` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Haiku 5.5` | **46.7×** (`$934`) | **38.4×** (`$3.8K`) | **38.4×** | Pro / Max |
| **Google AI** | `Gemini 4 Neon` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Hydrogen` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.2 Sol` *(+ Sol/Terra/Luna)* | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200 |
| **OpenAI** | `GPT-6.2 Astra` *(+ GPT-6 Astra)* | 1.0× *(not included)* | **17.6×** (`$1.8K`) | **17.7×** (`$3.5K`) | Pro 100 / Pro 200 |
| **Muse Code** | `Muse Wonder` *(+ Ember / Ember 1.1 / Spark)* | **8.1×** (`$121`, `$15` High) | **10.1×** (`$504`, `$50` Power) | **10.1×** | Muse Code High / Power |

> **Scope note:** Effective subscription cost reflects full monthly cap utilization under SemiAnalysis's workload mix; lighter usage scales effective cost proportionally. Plans not including `Fable 5.2` or `Astra` at `$20/mo` fall back to `1.0×` pay-as-you-go API pricing, and Muse plans are priced at `$15`/`$50`.

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity: Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

Because Anthropic subsidizes `Opus 5.5` **4.7× deeper** than `Fable 5.2` (`57.3×` vs. `12.3×`), Google subsidizes `Neon` **3× deeper** than `Carbon` (`26.1×` vs. `8.7×`, and doubles both at `$200/mo`), and OpenAI's `$20` Plus tier sits at `9.3×`, the subscription leaderboard flips completely from raw API pricing. Removing `$0.01` cost pre-rounding also corrects a `-13.9%` rounding artifact on `Claude Haiku 5.5 (low)` (`$0.0232` true vs. `$0.02` rounded), bringing its `$100/mo` MI score to `+8.1 ± 18.6` (`#4`) rather than an inflated `+17.7`.

| Tier | Mean MI $\text{AIC}_c$ Weights (RMSE) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | **Sat. Power `81.8%`** / Semi-Log `15.7%` / Shifted Log `2.5%` (`29.3` Elo) | `Claude Opus 5.5` (`58.9×`) and `Haiku 5.5` (`46.7×`) dominate while ChatGPT Plus sits at `9.3×` and `Fable 5.2` is unsubsidized | **`Claude Opus 5.5 (xhigh)`** (`+55.4 ± 22.0`) | `Opus 5.5 (max)` (`+44.9 ± 10.1`), `Claude Haiku 5.5 (low)` (`+32.6 ± 14.3`) |
| **`$100/mo`** | **Semi-Log `50.2%`** / Shifted Log `27.1%` / Box-Cox `22.7%` (`20.9` Elo) | `Opus 5.5 (xhigh)` (`57.3×`, `93.6%` Pareto) leads `Fable 5.2 (medium/low)` (`12.3×`); `Neon` (`26.1×`) crushes `Carbon` (`8.7×`, `-84.5`) | **`Claude Opus 5.5 (xhigh)`** (`+26.9 ± 23.2`) | `Claude Fable 5.2 (medium)` (`+15.3 ± 20.8`), `Claude Fable 5.2 (low)` (`+15.1 ± 22.2`) |
| **`$200/mo`** | **Sat. Power `50.3%`** / Semi-Log `39.9%` / Shifted Log `9.9%` (`21.6` Elo) | `Google AI Ultra 20x` doubles Google's subsidy to **`52.2×`**, vaulting `Gemini 4 Neon` into `#1` and `#2` | **`Gemini 4 Neon (medium)`** (`+26.2 ± 20.6`) | `Gemini 4 Neon (high)` (`+15.6 ± 20.9`), `Claude Opus 5.5 (xhigh)` (`+11.7 ± 22.7`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | -87.2 | **-59.7** | -40.6 | +26.9 |
| **Google** | 15 | -61.8 | **-60.0** | -58.3 | +5.7 |
| **OpenAI** | 33 | -86.0 | **-83.9** | -94.4 | -0.7 |
| **Muse** | 6 | -86.0 | **-120.5** | -100.4 | +7.3 |

---

## Full Subscription-Adjusted Ranking (All 80 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API Rubin MI ranking to the `$100/mo` subscription Rubin MI ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 80 configurations ranked relative to the Rubin MI Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | +29 | **Claude Opus 5.5** | xhigh | $4.57 | 57.3x | $0.0798 | 1349.9 | 1321.7 | **+26.9** | [-18.7, +72.0] | 93.6% | Interp |
| 2 | 0 | **Claude Fable 5.2** | medium | $2.06 | 12.3x | $0.1672 | 1382.9 | 1368.0 | **+15.3** | [-26.9, +57.8] | 65.7% | Extrap |
| 3 | -2 | **Claude Fable 5.2** | low | $1.71 | 12.3x | $0.1389 | 1371.8 | 1357.3 | **+15.1** | [-28.7, +56.3] | 64.1% | Extrap |
| 4 | +16 | **Claude Haiku 5.5** | low | $0.0232 | 38.4x | $0.0006 | 1039.8 | 1032.7 | **+8.1** | [-35.5, +38.2] | 88.9% | Extrap |
| 5 | -2 | **Muse Ember 1.1** | max | $0.0300 | 10.1x | $0.0030 | 1127 | 1119.7 | **+7.3** | [-12.3, +24.0] | 94.1% | Obs |
| 6 | +1 | **Gemini 4 Neon** | medium | $0.89 | 26.1x | $0.0339 | 1271.0 | 1268.0 | **+5.7** | [-43.9, +47.9] | 70.9% | Extrap |
| 7 | +37 | **Claude Opus 5.5** | max | $8.08 | 57.3x | $0.1410 | 1361 | 1357.5 | **+3.5** | [-33.4, +24.9] | 41.6% | Obs |
| 8 | +30 | **Claude Opus 5.5** | high | $2.44 | 57.3x | $0.0426 | 1283 | 1281.9 | **+1.1** | [-20.1, +17.9] | 59.3% | Obs |
| 9 | +4 | **GPT-6 Luna** | low | $0.0100 | 21.8x | $0.0005 | 1016 | 1016.7 | **-0.7** | [-34.2, +17.2] | 88.1% | Obs |
| 10 | +27 | **Claude Opus 5.5** | medium | $1.78 | 57.3x | $0.0311 | 1260.7 | 1263.1 | **-1.9** | [-54.8, +42.6] | 58.9% | Extrap |
| 11 | -6 | **Claude Fable 5.2** | high | $4.54 | 12.3x | $0.3694 | 1416.3 | 1418.9 | **-2.1** | [-34.6, +28.4] | 91.5% | Extrap |
| 12 | -8 | **Muse Ember** | max | $0.0200 | 10.1x | $0.0020 | 1094 | 1096.3 | **-2.3** | [-22.1, +12.9] | 69.9% | Obs |
| 13 | -7 | **Muse Ember** | xhigh | $0.0174 | 10.1x | $0.0017 | 1082.9 | 1088.2 | **-5.0** | [-54.9, +40.5] | 66.2% | Extrap |
| 14 | -3 | **Gemini 4 Neon** | high | $1.64 | 26.1x | $0.0629 | 1298.9 | 1306.8 | **-6.8** | [-59.3, +36.0] | 58.9% | Extrap |
| 15 | -5 | **Gemini 4 Neon** | low | $0.44 | 26.1x | $0.0168 | 1209.8 | 1224.7 | **-12.5** | [-63.8, +34.5] | 59.8% | Extrap |
| 16 | -2 | **GPT-6 Luna** | medium | $0.0300 | 21.8x | $0.0014 | 1060 | 1075.7 | **-15.7** | [-35.3, -2.4] | 66.8% | Obs |
| 17 | -9 | **GPT-6.1 Terra** | high | $0.28 | 21.8x | $0.0131 | 1186.8 | 1208.1 | **-20.0** | [-65.9, +17.5] | 58.3% | Interp |
| 18 | -1 | **Gemini 4 Hydrogen** | high | $0.97 | 26.1x | $0.0371 | 1253.3 | 1273.7 | **-20.4** | [-70.7, +23.3] | 29.4% | Extrap |
| 19 | +15 | **Claude Haiku 5.5** | medium | $0.0758 | 38.4x | $0.0020 | 1073.2 | 1096.5 | **-21.7** | [-68.8, +16.7] | 39.9% | Extrap |
| 20 | +23 | **Claude Opus 5.5** | low | $0.77 | 57.3x | $0.0135 | 1188.4 | 1211.4 | **-22.6** | [-72.5, +21.2] | 50.6% | Extrap |
| 21 | -6 | **GPT-6.1 Terra** | low | $0.0847 | 21.8x | $0.0039 | 1105.9 | 1134.9 | **-27.5** | [-80.4, +17.7] | 24.4% | Extrap |
| 22 | +5 | **Gemini 4 Neon** | xhigh | $2.69 | 26.1x | $0.1031 | 1310 | 1337.6 | **-27.6** | [-59.1, -8.4] | 5.1% | Obs |
| 23 | -11 | **GPT-6.1 Terra** | medium | $0.19 | 21.8x | $0.0087 | 1156 | 1183.9 | **-27.9** | [-47.0, -9.5] | 74.0% | Obs |
| 24 | -3 | **Gemini 4 Hydrogen** | medium | $0.45 | 26.1x | $0.0171 | 1197.6 | 1225.4 | **-27.9** | [-79.4, +18.7] | 34.8% | Extrap |
| 25 | -16 | **Claude Fable 5.2** | xhigh | $7.10 | 12.3x | $0.5773 | 1416.3 | 1447.9 | **-31.2** | [-96.9, +5.4] | 48.8% | Extrap |
| 26 | +2 | **Gemini 4 Hydrogen** | xhigh | $1.56 | 26.1x | $0.0598 | 1270 | 1303.2 | **-33.2** | [-57.4, -15.5] | 0.0% | Obs |
| 27 | -11 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0197 | 1199.1 | 1233.3 | **-33.7** | [-78.4, +6.0] | 28.4% | Interp |
| 28 | -5 | **GPT-6 Luna** | high | $0.0525 | 21.8x | $0.0024 | 1072.0 | 1107.7 | **-35.5** | [-84.4, +9.5] | 12.2% | Interp |
| 29 | +10 | **Claude Haiku 5.5** | high | $0.16 | 38.4x | $0.0042 | 1101 | 1139.6 | **-38.6** | [-58.2, -20.5] | 0.0% | Obs |
| 30 | +11 | **Claude Haiku 5.5** | xhigh | $0.27 | 38.4x | $0.0070 | 1128.8 | 1169.8 | **-40.0** | [-94.8, +7.6] | 41.1% | Extrap |
| 31 | -9 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1238.2 | **-40.2** | [-59.4, -23.5] | 7.7% | Obs |
| 32 | +15 | **Claude Sonnet 5.5** | xhigh | $2.34 | 42.1x | $0.0555 | 1257.4 | 1298.6 | **-41.2** | [-91.3, +6.9] | 6.4% | Interp |
| 33 | +13 | **Claude Sonnet 5.5** | high | $1.07 | 42.1x | $0.0254 | 1206 | 1249.7 | **-43.7** | [-63.6, -27.0] | 9.3% | Obs |
| 34 | -9 | **GPT-6.1 Sol** | high | $0.65 | 21.8x | $0.0297 | 1215.3 | 1259.5 | **-45.0** | [-95.4, +1.9] | 15.2% | Interp |
| 35 | -9 | **GPT-6.1 Sol** | xhigh | $0.77 | 21.8x | $0.0354 | 1224.0 | 1270.4 | **-46.4** | [-95.6, -1.5] | 10.4% | Interp |
| 36 | -7 | **GPT-6 Luna** | xhigh | $0.0726 | 21.8x | $0.0033 | 1080.0 | 1126.9 | **-46.8** | [-91.7, -1.8] | 5.0% | Interp |
| 37 | -13 | **Claude Fable 5.2** | max | $12.06 | 12.3x | $0.9805 | 1433 | 1482.4 | **-49.4** | [-143.7, -10.4] | 67.1% | Obs |
| 38 | -6 | **GPT-6.1 Terra** | max | $0.99 | 21.8x | $0.0454 | 1236 | 1285.9 | **-49.9** | [-71.3, -33.0] | 0.0% | Obs |
| 39 | -8 | **GPT-6 Luna** | max | $0.11 | 21.8x | $0.0050 | 1100 | 1151.0 | **-51.0** | [-70.6, -32.8] | 0.0% | Obs |
| 40 | -5 | **GPT-6.1 Sol** | max | $1.10 | 21.8x | $0.0505 | 1237 | 1292.5 | **-55.5** | [-78.1, -38.3] | 0.0% | Obs |
| 41 | -8 | **GPT-6.1 Sol** | low | $0.22 | 21.8x | $0.0101 | 1136.8 | 1192.7 | **-56.2** | [-103.9, -7.5] | 18.4% | Extrap |
| 42 | +9 | **Claude Sonnet 5.5** | medium | $0.54 | 42.1x | $0.0129 | 1150.3 | 1207.7 | **-56.7** | [-108.2, -5.3] | 14.6% | Extrap |
| 43 | -1 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1230 | 1288.3 | **-58.3** | [-79.9, -41.3] | 0.0% | Obs |
| 44 | +5 | **Claude Haiku 5.5** | max | $0.46 | 38.4x | $0.0119 | 1140.0 | 1201.6 | **-60.8** | [-116.2, -7.4] | 14.6% | Extrap |
| 45 | +13 | **Claude Sonnet 5.5** | max | $5.03 | 42.1x | $0.1195 | 1286 | 1347.0 | **-61.0** | [-94.9, -40.8] | 0.0% | Obs |
| 46 | +7 | **Claude Sonnet 5.5** | low | $0.37 | 42.1x | $0.0088 | 1122.5 | 1184.5 | **-61.8** | [-116.3, -10.0] | 16.6% | Extrap |
| 47 | -7 | **Gemini 4 Hydrogen** | low | $0.22 | 26.1x | $0.0085 | 1119.7 | 1183.0 | **-62.5** | [-120.7, -7.6] | 18.1% | Extrap |
| 48 | -30 | **Gemini 4 Carbon** | high | $2.26 | 8.7x | $0.2598 | 1312 | 1396.5 | **-84.5** | [-133.1, -58.5] | 0.0% | Obs |
| 49 | -30 | **Gemini 4 Carbon** | medium | $1.95 | 8.7x | $0.2239 | 1300.9 | 1387.8 | **-86.9** | [-160.2, -30.7] | 0.1% | Extrap |
| 50 | +5 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0566 | 1213.3 | 1300.8 | **-87.0** | [-142.2, -34.1] | 0.3% | Extrap |
| 51 | -6 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 21.8x | $0.0116 | 1111.5 | 1200.6 | **-87.9** | [-137.0, -40.0] | 1.6% | Extrap |
| 52 | -4 | **GPT-6.2 Sol** | medium | $0.52 | 21.8x | $0.0236 | 1151.2 | 1245.4 | **-94.4** | [-147.5, -40.4] | 0.5% | Extrap |
| 53 | -3 | **GPT-6.2 Sol** | high | $0.68 | 21.8x | $0.0314 | 1167.9 | 1263.1 | **-95.3** | [-152.8, -45.2] | 0.4% | Extrap |
| 54 | 0 | **GPT-6 Luna** | non-reasoning | $0.0514 | 21.8x | $0.0024 | 1010.4 | 1105.7 | **-96.0** | [-148.0, -45.9] | 0.0% | Extrap |
| 55 | -3 | **GPT-6.2 Sol** | xhigh | $0.78 | 21.8x | $0.0359 | 1173.4 | 1271.2 | **-98.1** | [-151.6, -47.3] | 0.8% | Extrap |
| 56 | 0 | **GPT-6.2 Sol** | low | $0.24 | 21.8x | $0.0112 | 1089.9 | 1200.1 | **-110.4** | [-163.6, -55.6] | 0.4% | Extrap |
| 57 | -21 | **Gemini 4 Carbon** | low | $2.11 | 8.7x | $0.2423 | 1278.6 | 1391.8 | **-114.8** | [-182.1, -58.9] | 0.0% | Extrap |
| 58 | -1 | **GPT-6.2 Sol** | max | $1.17 | 21.8x | $0.0537 | 1179 | 1296.4 | **-117.4** | [-140.6, -99.8] | 0.0% | Obs |
| 59 | +4 | **GPT-6 Astra** | high | $3.77 | 17.6x | $0.2141 | 1258.9 | 1384.7 | **-126.5** | [-193.6, -70.8] | 0.0% | Extrap |
| 60 | -1 | **GPT-6.2 Astra** | high | $2.14 | 17.6x | $0.1214 | 1220.9 | 1348.9 | **-127.0** | [-183.1, -76.4] | 0.0% | Extrap |
| 61 | 0 | **GPT-6.2 Astra** | xhigh | $2.55 | 17.6x | $0.1452 | 1232.0 | 1360.4 | **-127.2** | [-185.4, -72.0] | 0.1% | Extrap |
| 62 | -2 | **GPT-6.2 Astra** | medium | $1.71 | 17.6x | $0.0971 | 1204.2 | 1334.5 | **-129.7** | [-186.6, -76.1] | 0.0% | Extrap |
| 63 | +1 | **GPT-6 Astra** | medium | $3.22 | 17.6x | $0.1832 | 1242.2 | 1374.2 | **-132.6** | [-201.0, -76.1] | 0.0% | Extrap |
| 64 | +1 | **GPT-6 Astra** | xhigh | $4.21 | 17.6x | $0.2392 | 1258.9 | 1391.3 | **-132.8** | [-201.2, -75.1] | 0.0% | Extrap |
| 65 | -3 | **GPT-6.2 Astra** | low | $0.75 | 17.6x | $0.0429 | 1142.9 | 1283.3 | **-139.3** | [-194.8, -86.8] | 0.0% | Extrap |
| 66 | +2 | **Gemini 3.8 Flash** | medium | $0.76 | 26.1x | $0.0292 | 1118.4 | 1258.6 | **-140.3** | [-190.4, -86.8] | 0.0% | Extrap |
| 67 | +2 | **Gemini 3.8 Flash** | high | $0.87 | 26.1x | $0.0333 | 1124 | 1266.6 | **-142.6** | [-163.0, -126.7] | 0.0% | Obs |
| 68 | -2 | **GPT-6 Astra** | low | $1.78 | 17.6x | $0.1010 | 1192.1 | 1336.7 | **-144.7** | [-203.5, -89.6] | 0.0% | Extrap |
| 69 | +2 | **GPT-6 Sol** | max | $2.03 | 21.8x | $0.0931 | 1181 | 1331.2 | **-150.2** | [-180.3, -131.3] | 0.0% | Obs |
| 70 | +3 | **GPT-6 Astra** | max | $6.84 | 17.6x | $0.3886 | 1270 | 1422.4 | **-152.4** | [-213.2, -123.5] | 0.0% | Obs |
| 71 | -1 | **GPT-6.2 Astra** | max | $3.89 | 17.6x | $0.2210 | 1232 | 1386.2 | **-154.2** | [-199.8, -129.7] | 0.0% | Obs |
| 72 | +8 | **Claude Opus 5** | max | $7.05 | 57.3x | $0.1230 | 1185 | 1348.8 | **-163.8** | [-198.0, -143.4] | 0.0% | Obs |
| 73 | -1 | **Claude Fable 5.1** | high | $6.14 | 12.3x | $0.4995 | 1261.9 | 1438.7 | **-176.5** | [-265.4, -116.8] | 0.0% | Extrap |
| 74 | +2 | **Claude Fable 5.1** | xhigh | $8.56 | 12.3x | $0.6957 | 1278.6 | 1460.3 | **-180.3** | [-275.0, -118.0] | 0.0% | Extrap |
| 75 | -1 | **Claude Fable 5.1** | medium | $4.66 | 12.3x | $0.3786 | 1239.6 | 1421.2 | **-181.1** | [-259.3, -124.1] | 0.0% | Extrap |
| 76 | -1 | **Claude Fable 5.1** | low | $3.82 | 12.3x | $0.3104 | 1217.3 | 1407.8 | **-190.2** | [-263.6, -129.7] | 0.0% | Extrap |
| 77 | -10 | **Muse Spark 1.3** | max | $0.66 | 10.1x | $0.0653 | 1113 | 1308.8 | **-195.8** | [-221.5, -177.9] | 0.0% | Obs |
| 78 | -1 | **Claude Fable 5.1** | max | $10.08 | 12.3x | $0.8195 | 1273 | 1470.7 | **-197.7** | [-286.9, -161.0] | 0.0% | Obs |
| 79 | -1 | **Muse Wonder** | high | $1.29 | 10.1x | $0.1282 | 1091.3 | 1351.9 | **-259.3** | [-319.9, -206.3] | 0.0% | Extrap |
| 80 | -1 | **Muse Wonder** | max | $1.90 | 10.1x | $0.1881 | 1108 | 1375.9 | **-267.9** | [-310.5, -244.6] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API MI workbook, Subscription MI workbook, all charts & docs/index.html
```
