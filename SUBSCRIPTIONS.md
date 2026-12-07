# Subscription-Adjusted Tokenomics: Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **79 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*) rather than raw API list prices.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`, plus `Muse Code Power $50`) and defining each model's **Effective Subscription Cost** as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{SemiAnalysis Subsidy Multiple}}$$

a **Semi-Log Frontier Curve** fits the **22 non-dominated subscription configurations** with **$R^2 = 0.9744$** (frontier $\text{RMSE} = 19.2$ Elo):

$$\widehat{\text{Subscription Frontier Score}} = 1444.9 + 58.2 \times \ln(\text{Sub-Adjusted Cost})$$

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
| **Muse Code** | `Muse Wonder` *(+ Ember/Spark)* | **8.1×** (`$121`, `$15` High) | **10.1×** (`$504`, `$50` Power) | **10.1×** | Muse Code High / Power |

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity: Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

Because Anthropic subsidizes `Opus 5.5` **4.7× deeper** than `Fable 5.2` (`57.3×` vs. `12.3×`), Google subsidizes `Neon` **3× deeper** than `Carbon` (`26.1×` vs. `8.7×`, and doubles both at `$200/mo`), and OpenAI's `$20` Plus tier is only `9.3×`, the subscription leaderboard flips completely from raw API pricing:

| Tier | Plans Compared | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | Claude Pro, Google AI Pro, ChatGPT Plus, Muse High | `Claude Opus 5.5` gets a massive **`58.9×`** subsidy while ChatGPT Plus sits at just `9.3×` | **`Claude Opus 5.5 (xhigh)`** (`+80.0`) | `Opus 5.5 (max)` (`+64.7`), `Gemini 4 Neon (high)` (`+50.2`) |
| **`$100/mo`** | Claude Max, Google AI Ultra 5x, ChatGPT Pro 100, Muse Power | `Opus 5.5` (`57.3×`) crushes `Fable 5.2` (`12.3×`, `#10` at `+6.1`); `Neon` (`26.1×`) crushes `Carbon` (`8.7×`, `-75.1`) | **`Claude Opus 5.5 (xhigh)`** (`+41.3`) | `Gemini 4 Neon (medium)` (`+23.8`), `Opus 5.5 (high)` (`+20.6`) |
| **`$200/mo`** | Claude Ultra, Google AI Ultra 20x, ChatGPT Pro 200, Muse Power | `Google AI Ultra 20x` doubles Google's subsidy to **`52.2×`**, vaulting `Gemini 4 Neon` into `#1`, `#2`, `#4`, and `#5` | **`Gemini 4 Neon (medium)`** (`+52.1`) | `Gemini 4 Neon (high)` (`+44.3`), `Claude Opus 5.5 (xhigh)` (`+30.3`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Google** | 15 | -40.5 | **-46.4** | -43.0 | +23.8 |
| **Anthropic** | 26 | -70.2 | **-49.2** | -26.2 | +41.3 |
| **OpenAI** | 33 | -56.6 | **-60.5** | -39.7 | +18.5 |
| **Muse** | 5 | -82.9 | **-124.0** | -166.6 | +14.4 |

---

## Full Subscription-Adjusted Ranking (All 79 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API frontier ranking to the subscription-adjusted frontier ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 79 configurations ranked relative to the Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | +21 | **Claude Opus 5.5** | xhigh | $4.49 | 57.3x | $0.0784 | 1338 | 1296.7 | **+41.3** | Interp | Yes |
| 2 | +4 | **Gemini 4 Neon** | medium | $0.89 | 26.1x | $0.0341 | 1272 | 1248.2 | **+23.8** | Extrap | Yes |
| 3 | +30 | **Claude Opus 5.5** | high | $2.21 | 57.3x | $0.0386 | 1276 | 1255.4 | **+20.6** | Obs | Yes |
| 4 | +8 | **GPT-6 Luna** | low | $0.01 | 21.8x | $0.0005 | 1016 | 997.5 | **+18.5** | Obs | Yes |
| 5 | +2 | **Gemini 4 Neon** | high | $1.70 | 26.1x | $0.0651 | 1302 | 1285.9 | **+16.1** | Extrap | Yes |
| 6 | -5 | **Muse Ember** | max | $0.02 | 10.1x | $0.0020 | 1097 | 1082.6 | **+14.4** | Obs | Yes |
| 7 | +43 | **Claude Opus 5.5** | max | $8.54 | 57.3x | $0.1490 | 1348 | 1334.1 | **+13.9** | Obs | Yes |
| 8 | +28 | **Claude Haiku 5.5** | low | $0.02 | 38.4x | $0.0005 | 1017 | 1004.9 | **+12.1** | Extrap | Yes |
| 9 | +30 | **Claude Opus 5.5** | medium | $1.59 | 57.3x | $0.0277 | 1245 | 1236.3 | **+8.7** | Extrap | Yes |
| 10 | -8 | **Claude Fable 5.2** | medium | $2.81 | 12.3x | $0.2285 | 1365 | 1358.9 | **+6.1** | Extrap | Yes |
| 11 | -6 | **Claude Fable 5.2** | high | $6.44 | 12.3x | $0.5236 | 1412 | 1407.2 | **+4.8** | Extrap | Yes |
| 12 | -8 | **Muse Ember** | xhigh | $0.02 | 10.1x | $0.0020 | 1086 | 1082.6 | **+3.4** | Extrap |  |
| 13 | -10 | **Claude Fable 5.2** | low | $2.32 | 12.3x | $0.1886 | 1350 | 1347.8 | **+2.2** | Extrap | Yes |
| 14 | -6 | **Gemini 4 Neon** | low | $0.43 | 26.1x | $0.0165 | 1206 | 1205.9 | **+0.1** | Extrap | Yes |
| 15 | +1 | **Gemini 4 Neon** | xhigh | $2.85 | 26.1x | $0.1092 | 1314 | 1316.0 | **-2.0** | Obs |  |
| 16 | -6 | **Gemini 4 Hydrogen** | high | $0.91 | 26.1x | $0.0349 | 1244 | 1249.5 | **-5.5** | Extrap |  |
| 17 | -8 | **GPT-6.1 Terra** | high | $0.31 | 21.8x | $0.0142 | 1183 | 1197.3 | **-14.3** | Interp | Yes |
| 18 | +23 | **Claude Haiku 5.5** | medium | $0.07 | 38.4x | $0.0018 | 1063 | 1077.8 | **-14.8** | Extrap | Yes |
| 19 | +19 | **Claude Haiku 5.5** | xhigh | $0.27 | 38.4x | $0.0070 | 1141 | 1156.4 | **-15.4** | Extrap | Yes |
| 20 | -5 | **GPT-6.1 Terra** | low | $0.09 | 21.8x | $0.0041 | 1109 | 1125.4 | **-16.4** | Extrap | Yes |
| 21 | 0 | **Gemini 4 Hydrogen** | xhigh | $1.50 | 26.1x | $0.0575 | 1262 | 1278.6 | **-16.6** | Obs |  |
| 22 | +2 | **GPT-6 Luna** | medium | $0.04 | 21.8x | $0.0018 | 1061 | 1078.2 | **-17.2** | Obs |  |
| 23 | -12 | **GPT-6.1 Sol** | medium | $0.50 | 21.8x | $0.0229 | 1207 | 1225.2 | **-18.2** | Obs | Yes |
| 24 | -11 | **GPT-6.1 Terra** | medium | $0.20 | 21.8x | $0.0092 | 1153 | 1171.8 | **-18.8** | Obs | Yes |
| 25 | -5 | **Gemini 4 Hydrogen** | medium | $0.41 | 26.1x | $0.0157 | 1184 | 1203.1 | **-19.1** | Extrap | Yes |
| 26 | +20 | **Claude Sonnet 5.5** | xhigh | $2.00 | 42.1x | $0.0475 | 1248 | 1267.5 | **-19.5** | Interp |  |
| 27 | -13 | **Claude Fable 5.2** | xhigh | $10.28 | 12.3x | $0.8358 | 1412 | 1434.4 | **-22.4** | Extrap |  |
| 28 | +16 | **Claude Haiku 5.5** | high | $0.16 | 38.4x | $0.0042 | 1102 | 1125.9 | **-23.9** | Obs |  |
| 29 | -12 | **GPT-6.1 Terra** | xhigh | $0.47 | 21.8x | $0.0216 | 1196 | 1221.6 | **-25.6** | Interp |  |
| 30 | -12 | **GPT-6.1 Sol** | low | $0.23 | 21.8x | $0.0106 | 1153 | 1180.0 | **-27.0** | Extrap |  |
| 31 | +17 | **Claude Sonnet 5.5** | high | $0.86 | 42.1x | $0.0204 | 1190 | 1218.4 | **-28.4** | Obs |  |
| 32 | -13 | **GPT-6.1 Sol** | high | $0.76 | 21.8x | $0.0349 | 1221 | 1249.5 | **-28.5** | Interp |  |
| 33 | -3 | **GPT-6 Luna** | high | $0.06 | 21.8x | $0.0028 | 1073 | 1101.8 | **-28.8** | Interp |  |
| 34 | +1 | **Claude Fable 5.2** | max | $17.89 | 12.3x | $1.4545 | 1435 | 1466.7 | **-31.7** | Obs | Yes |
| 35 | -10 | **GPT-6.2 Sol** | medium | $0.47 | 21.8x | $0.0216 | 1189 | 1221.6 | **-32.6** | Extrap |  |
| 36 | +11 | **Claude Haiku 5.5** | max | $0.48 | 38.4x | $0.0125 | 1156 | 1189.8 | **-33.8** | Extrap | Yes |
| 37 | -9 | **GPT-6.1 Sol** | xhigh | $0.94 | 21.8x | $0.0431 | 1228 | 1261.9 | **-33.9** | Interp |  |
| 38 | +15 | **Claude Sonnet 5.5** | max | $4.56 | 42.1x | $0.1083 | 1281 | 1315.5 | **-34.5** | Obs |  |
| 39 | -12 | **GPT-6.2 Sol** | high | $0.63 | 21.8x | $0.0289 | 1204 | 1238.6 | **-34.6** | Extrap |  |
| 40 | -8 | **GPT-6 Luna** | max | $0.11 | 21.8x | $0.0050 | 1100 | 1137.1 | **-37.1** | Obs |  |
| 41 | -12 | **GPT-6.2 Sol** | xhigh | $0.72 | 21.8x | $0.0330 | 1209 | 1246.4 | **-37.4** | Extrap |  |
| 42 | -5 | **GPT-6 Luna** | xhigh | $0.08 | 21.8x | $0.0037 | 1080 | 1118.5 | **-38.5** | Interp |  |
| 43 | -12 | **GPT-6.2 Sol** | low | $0.21 | 21.8x | $0.0096 | 1135 | 1174.7 | **-39.7** | Extrap |  |
| 44 | +10 | **Claude Opus 5.5** | low | $0.66 | 57.3x | $0.0115 | 1144 | 1185.1 | **-41.1** | Extrap |  |
| 45 | -11 | **GPT-6.1 Terra** | max | $1.14 | 21.8x | $0.0523 | 1232 | 1273.1 | **-41.1** | Obs |  |
| 46 | -4 | **Gemini 4 Argon** | high | $1.41 | 26.1x | $0.0540 | 1232 | 1275.0 | **-43.0** | Obs |  |
| 47 | -7 | **GPT-6.1 Sol** | max | $1.45 | 21.8x | $0.0665 | 1238 | 1287.1 | **-49.1** | Obs |  |
| 48 | -5 | **GPT-6.2 Sol** | max | $1.10 | 21.8x | $0.0505 | 1214 | 1271.1 | **-57.1** | Obs |  |
| 49 | 0 | **Gemini 4 Hydrogen** | low | $0.19 | 26.1x | $0.0073 | 1100 | 1158.4 | **-58.4** | Extrap |  |
| 50 | +7 | **Claude Sonnet 5.5** | medium | $0.42 | 42.1x | $0.0100 | 1112 | 1176.7 | **-64.7** | Extrap |  |
| 51 | +1 | **Gemini 4 Argon** | medium | $1.71 | 26.1x | $0.0655 | 1214 | 1286.2 | **-72.2** | Extrap |  |
| 52 | -29 | **Gemini 4 Carbon** | high | $2.84 | 8.7x | $0.3264 | 1305 | 1379.7 | **-74.7** | Obs |  |
| 53 | -2 | **GPT-6.1 Terra** | non-reasoning | $0.27 | 21.8x | $0.0124 | 1114 | 1189.3 | **-75.3** | Extrap |  |
| 54 | -28 | **Gemini 4 Carbon** | medium | $2.43 | 8.7x | $0.2793 | 1293 | 1370.6 | **-77.6** | Extrap |  |
| 55 | +10 | **Claude Sonnet 5.5** | low | $0.28 | 42.1x | $0.0067 | 1074 | 1153.1 | **-79.1** | Extrap |  |
| 56 | -1 | **GPT-6 Luna** | non-reasoning | $0.06 | 21.8x | $0.0028 | 1011 | 1101.8 | **-90.8** | Extrap |  |
| 57 | +2 | **GPT-6 Astra** | high | $4.93 | 17.6x | $0.2801 | 1272 | 1370.8 | **-98.8** | Extrap |  |
| 58 | +4 | **GPT-6 Astra** | medium | $4.19 | 17.6x | $0.2381 | 1257 | 1361.3 | **-104.3** | Extrap |  |
| 59 | +5 | **GPT-6 Astra** | xhigh | $5.54 | 17.6x | $0.3148 | 1272 | 1377.6 | **-105.6** | Extrap |  |
| 60 | -15 | **Gemini 4 Carbon** | low | $2.64 | 8.7x | $0.3034 | 1269 | 1375.5 | **-106.5** | Extrap |  |
| 61 | -1 | **GPT-6.2 Astra** | high | $2.61 | 17.6x | $0.1483 | 1226 | 1333.8 | **-107.8** | Extrap |  |
| 62 | +1 | **GPT-6.2 Astra** | xhigh | $3.14 | 17.6x | $0.1784 | 1236 | 1344.5 | **-108.5** | Extrap |  |
| 63 | -5 | **GPT-6.2 Astra** | medium | $2.06 | 17.6x | $0.1170 | 1211 | 1320.0 | **-109.0** | Extrap |  |
| 64 | -3 | **GPT-6 Astra** | low | $2.25 | 17.6x | $0.1278 | 1213 | 1325.2 | **-112.2** | Extrap |  |
| 65 | -9 | **GPT-6.2 Astra** | low | $0.88 | 17.6x | $0.0500 | 1157 | 1270.5 | **-113.5** | Extrap |  |
| 66 | +5 | **GPT-6 Astra** | max | $9.21 | 17.6x | $0.5233 | 1282 | 1407.2 | **-125.2** | Obs |  |
| 67 | +1 | **Gemini 3.8 Flash** | medium | $0.81 | 26.1x | $0.0310 | 1114 | 1242.8 | **-128.8** | Extrap |  |
| 68 | +4 | **Gemini 3.8 Flash** | high | $0.93 | 26.1x | $0.0356 | 1120 | 1250.8 | **-130.8** | Obs |  |
| 69 | 0 | **GPT-6 Sol** | max | $2.14 | 21.8x | $0.0982 | 1176 | 1309.8 | **-133.8** | Obs |  |
| 70 | -3 | **GPT-6.2 Astra** | max | $4.88 | 17.6x | $0.2773 | 1236 | 1370.2 | **-134.2** | Obs |  |
| 71 | +2 | **Claude Fable 5.1** | xhigh | $9.20 | 12.3x | $0.7480 | 1280 | 1428.0 | **-148.0** | Extrap |  |
| 72 | -2 | **Claude Fable 5.1** | high | $6.51 | 12.3x | $0.5293 | 1256 | 1407.8 | **-151.8** | Extrap |  |
| 73 | +6 | **Claude Opus 5** | max | $9.68 | 57.3x | $0.1689 | 1179 | 1341.4 | **-162.4** | Obs |  |
| 74 | +1 | **Claude Fable 5.1** | max | $10.92 | 12.3x | $0.8878 | 1272 | 1437.9 | **-165.9** | Obs |  |
| 75 | -1 | **Claude Fable 5.1** | medium | $4.87 | 12.3x | $0.3959 | 1225 | 1390.9 | **-165.9** | Extrap |  |
| 76 | -10 | **Muse Spark 1.3** | max | $0.58 | 10.1x | $0.0574 | 1112 | 1278.6 | **-166.6** | Obs |  |
| 77 | -1 | **Claude Fable 5.1** | low | $3.95 | 12.3x | $0.3211 | 1194 | 1378.8 | **-184.8** | Extrap |  |
| 78 | -1 | **Muse Wonder** | high | $1.17 | 10.1x | $0.1158 | 1087 | 1319.4 | **-232.4** | Extrap |  |
| 79 | -1 | **Muse Wonder** | max | $1.75 | 10.1x | $0.1733 | 1104 | 1342.8 | **-238.8** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API workbook, Subscription workbook, all charts & docs/index.html
```
