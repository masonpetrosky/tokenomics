# Subscription-Adjusted Tokenomics: Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **80 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*) rather than raw API list prices.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`, plus `Muse Code Power $50`) and defining each model's **Effective Subscription Cost** as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{SemiAnalysis Subsidy Multiple}}$$

each subscription tier's Pareto frontier is fitted using the unified **$\text{AIC}_c$ monotone-concave selector** ([`frontier.py`](frontier.py): `Semi-Log`, `Generalized Box-Cox Power Law`, and `Shifted Log`). On the `$100/mo` tier, **Semi-Log** wins on $\text{AIC}_c$ (`120.6`) across the **19 non-dominated subscription configurations** with **$R^2 = 0.9755$** (frontier $\text{RMSE} = 19.6$ Elo):

$$\widehat{\text{Subscription Frontier Score}} = 1461.2 + 59.5 \times \ln(\text{Sub-Adjusted Cost})$$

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

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity: Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

Because Anthropic subsidizes `Opus 5.5` **4.7× deeper** than `Fable 5.2` (`57.3×` vs. `12.3×`), Google subsidizes `Neon` **3× deeper** than `Carbon` (`26.1×` vs. `8.7×`, and doubles both at `$200/mo`), and OpenAI's `$20` Plus tier is only `9.3×`, the subscription leaderboard flips completely from raw API pricing. On `$20/mo`, where unsubsidized top-end `Fable 5.2` creates sharp saturation in log-cost, $\text{AIC}_c$ selects the **Saturating Box-Cox Power Law** ($p < 0$, cutting `$20/mo` frontier RMSE from `38.8` → `29.5` Elo, $\Delta\text{AIC}_c = -6.5$), while on `$100/mo` and `$200/mo` **Semi-Log** wins on $\text{AIC}_c$ (`120.6` and `101.8`):

| Tier | Selected Frontier Curve ($\text{AIC}_c$) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | Saturating Power ($1623.8 - 243.1 \cdot C^{-0.125}$, $R^2=0.9418$) | `Claude Opus 5.5` (`58.9×`) and `Haiku 5.5` (`46.7×`) dominate while ChatGPT Plus sits at `9.3×` and `Fable 5.2` is unsubsidized | **`Claude Opus 5.5 (xhigh)`** (`+61.2`) | `Opus 5.5 (max)` (`+49.1`), `Claude Haiku 5.5 (low)` (`+48.4`) |
| **`$100/mo`** | Semi-Log ($1461.2 + 59.5 \ln C$, $R^2=0.9755$) | `Opus 5.5 (xhigh)` (`57.3×`, `+39.3`) leads by 20+ Elo over `Fable 5.2 (medium)` (`12.3×`, `#2` at `+19.1`); `Neon` (`26.1×`) crushes `Carbon` (`8.7×`, `-69.0`) | **`Claude Opus 5.5 (xhigh)`** (`+39.3`) | `Claude Fable 5.2 (medium)` (`+19.1`), `Claude Haiku 5.5 (low)` (`+17.7`) |
| **`$200/mo`** | Semi-Log ($1476.4 + 59.7 \ln C$, $R^2=0.9737$) | `Google AI Ultra 20x` doubles Google's subsidy to **`52.2×`**, vaulting `Gemini 4 Neon` into `#1` and `#2` | **`Gemini 4 Neon (medium)`** (`+36.6`) | `Gemini 4 Neon (high)` (`+28.2`), `Claude Opus 5.5 (xhigh)` (`+25.9`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | -78.4 | **-51.4** | -32.5 | +39.3 |
| **Google** | 15 | -48.4 | **-51.6** | -49.4 | +9.9 |
| **OpenAI** | 33 | -69.4 | **-72.8** | -84.9 | +12.3 |
| **Muse** | 6 | -78.9 | **-113.3** | -96.8 | +12.1 |

---

## Full Subscription-Adjusted Ranking (All 80 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API frontier ranking to the subscription-adjusted frontier ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 80 configurations ranked relative to the Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | +30 | **Claude Opus 5.5** | xhigh | $4.57 | 57.3x | $0.0798 | 1350 | 1310.7 | **+39.3** | Interp | Yes |
| 2 | +1 | **Claude Fable 5.2** | medium | $2.06 | 12.3x | $0.1675 | 1374 | 1354.9 | **+19.1** | Extrap | Yes |
| 3 | +29 | **Claude Haiku 5.5** | low | $0.02 | 38.4x | $0.0005 | 1029 | 1011.3 | **+17.7** | Extrap | Yes |
| 4 | -3 | **Claude Fable 5.2** | low | $1.71 | 12.3x | $0.1390 | 1361 | 1343.8 | **+17.2** | Extrap | Yes |
| 5 | +42 | **Claude Opus 5.5** | max | $8.08 | 57.3x | $0.1410 | 1361 | 1344.6 | **+16.4** | Obs |  |
| 6 | +28 | **GPT-6 Luna** | low | $0.01 | 21.8x | $0.0005 | 1016 | 1003.7 | **+12.3** | Obs | Yes |
| 7 | -5 | **Muse Ember 1.1** | max | $0.03 | 10.1x | $0.0030 | 1127 | 1114.9 | **+12.1** | Obs | Yes |
| 8 | -4 | **Claude Fable 5.2** | high | $4.54 | 12.3x | $0.3691 | 1413 | 1401.9 | **+11.1** | Extrap | Yes |
| 9 | -2 | **Gemini 4 Neon** | medium | $0.89 | 26.1x | $0.0341 | 1270 | 1260.1 | **+9.9** | Extrap | Yes |
| 10 | +30 | **Claude Opus 5.5** | high | $2.44 | 57.3x | $0.0426 | 1283 | 1273.4 | **+9.6** | Obs | Yes |
| 11 | -6 | **Muse Ember** | max | $0.02 | 10.1x | $0.0020 | 1094 | 1090.7 | **+3.3** | Obs | Yes |
| 12 | +30 | **Claude Opus 5.5** | medium | $1.78 | 57.3x | $0.0311 | 1257 | 1254.6 | **+2.4** | Extrap | Yes |
| 13 | 0 | **Gemini 4 Neon** | high | $1.64 | 26.1x | $0.0628 | 1298 | 1296.5 | **+1.5** | Extrap | Yes |
| 14 | -8 | **Muse Ember** | xhigh | $0.02 | 10.1x | $0.0020 | 1083 | 1090.7 | **-7.7** | Extrap |  |
| 15 | +2 | **GPT-6 Luna** | medium | $0.03 | 21.8x | $0.0014 | 1060 | 1069.1 | **-9.1** | Obs | Yes |
| 16 | -5 | **Gemini 4 Neon** | low | $0.44 | 26.1x | $0.0169 | 1206 | 1218.2 | **-12.2** | Extrap | Yes |
| 17 | -2 | **Gemini 4 Hydrogen** | high | $0.97 | 26.1x | $0.0372 | 1253 | 1265.3 | **-12.3** | Extrap |  |
| 18 | -10 | **GPT-6.1 Terra** | high | $0.28 | 21.8x | $0.0128 | 1187 | 1202.0 | **-15.0** | Interp | Yes |
| 19 | -7 | **Claude Fable 5.2** | xhigh | $7.10 | 12.3x | $0.5772 | 1413 | 1428.5 | **-15.5** | Extrap |  |
| 20 | +10 | **Gemini 4 Neon** | xhigh | $2.69 | 26.1x | $0.1031 | 1310 | 1326.0 | **-16.0** | Obs |  |
| 21 | -12 | **GPT-6.1 Terra** | low | $0.08 | 21.8x | $0.0037 | 1111 | 1127.5 | **-16.5** | Extrap |  |
| 22 | -12 | **GPT-6.1 Terra** | medium | $0.19 | 21.8x | $0.0087 | 1156 | 1178.9 | **-22.9** | Obs | Yes |
| 23 | +6 | **Gemini 4 Hydrogen** | xhigh | $1.56 | 26.1x | $0.0598 | 1270 | 1293.5 | **-23.5** | Obs |  |
| 24 | -6 | **Gemini 4 Hydrogen** | medium | $0.45 | 26.1x | $0.0172 | 1195 | 1219.5 | **-24.5** | Extrap |  |
| 25 | +10 | **Claude Haiku 5.5** | medium | $0.08 | 38.4x | $0.0021 | 1068 | 1093.8 | **-25.8** | Extrap |  |
| 26 | +1 | **Claude Fable 5.2** | max | $12.06 | 12.3x | $0.9805 | 1433 | 1460.0 | **-27.0** | Obs | Yes |
| 27 | -6 | **GPT-6 Luna** | high | $0.05 | 21.8x | $0.0023 | 1072 | 1099.5 | **-27.5** | Interp |  |
| 28 | -14 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0197 | 1199 | 1227.6 | **-28.6** | Interp |  |
| 29 | +7 | **Claude Haiku 5.5** | xhigh | $0.27 | 38.4x | $0.0070 | 1134 | 1166.2 | **-32.2** | Extrap | Yes |
| 30 | +21 | **Claude Sonnet 5.5** | xhigh | $2.34 | 42.1x | $0.0556 | 1257 | 1289.2 | **-32.2** | Interp |  |
| 31 | +21 | **Claude Opus 5.5** | low | $0.77 | 57.3x | $0.0134 | 1172 | 1204.7 | **-32.7** | Extrap |  |
| 32 | -16 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1198 | 1231.6 | **-33.6** | Obs |  |
| 33 | +4 | **Claude Haiku 5.5** | high | $0.16 | 38.4x | $0.0042 | 1101 | 1135.0 | **-34.0** | Obs |  |
| 34 | +12 | **Claude Sonnet 5.5** | high | $1.07 | 42.1x | $0.0254 | 1206 | 1242.6 | **-36.6** | Obs |  |
| 35 | -12 | **GPT-6.1 Sol** | high | $0.65 | 21.8x | $0.0298 | 1215 | 1252.1 | **-37.1** | Interp | Yes |
| 36 | -10 | **GPT-6.1 Sol** | xhigh | $0.77 | 21.8x | $0.0353 | 1224 | 1262.2 | **-38.2** | Interp |  |
| 37 | -13 | **GPT-6 Luna** | xhigh | $0.07 | 21.8x | $0.0032 | 1080 | 1119.5 | **-39.5** | Interp |  |
| 38 | -10 | **GPT-6.1 Terra** | max | $0.99 | 21.8x | $0.0454 | 1236 | 1277.2 | **-41.2** | Obs |  |
| 39 | -17 | **GPT-6.1 Sol** | low | $0.22 | 21.8x | $0.0101 | 1144 | 1187.7 | **-43.7** | Extrap |  |
| 40 | -15 | **GPT-6 Luna** | max | $0.11 | 21.8x | $0.0050 | 1100 | 1146.4 | **-46.4** | Obs |  |
| 41 | -8 | **GPT-6.1 Sol** | max | $1.10 | 21.8x | $0.0505 | 1237 | 1283.5 | **-46.5** | Obs |  |
| 42 | +19 | **Claude Sonnet 5.5** | max | $5.03 | 42.1x | $0.1195 | 1286 | 1334.8 | **-48.8** | Obs |  |
| 43 | -2 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1230 | 1279.4 | **-49.4** | Obs |  |
| 44 | 0 | **Claude Haiku 5.5** | max | $0.46 | 38.4x | $0.0120 | 1147 | 1197.9 | **-50.9** | Extrap |  |
| 45 | +9 | **Claude Sonnet 5.5** | medium | $0.54 | 42.1x | $0.0128 | 1140 | 1201.9 | **-61.9** | Extrap |  |
| 46 | -7 | **Gemini 4 Hydrogen** | low | $0.22 | 26.1x | $0.0084 | 1115 | 1177.0 | **-62.0** | Extrap |  |
| 47 | -28 | **Gemini 4 Carbon** | high | $2.26 | 8.7x | $0.2598 | 1312 | 1381.0 | **-69.0** | Obs |  |
| 48 | +8 | **Claude Sonnet 5.5** | low | $0.37 | 42.1x | $0.0088 | 1108 | 1179.4 | **-71.4** | Extrap |  |
| 49 | -29 | **Gemini 4 Carbon** | medium | $1.95 | 8.7x | $0.2241 | 1300 | 1372.2 | **-72.2** | Extrap |  |
| 50 | +5 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0567 | 1213 | 1290.4 | **-77.4** | Extrap |  |
| 51 | -8 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 21.8x | $0.0115 | 1116 | 1195.3 | **-79.3** | Extrap |  |
| 52 | -7 | **GPT-6.2 Sol** | medium | $0.52 | 21.8x | $0.0239 | 1154 | 1238.9 | **-84.9** | Extrap |  |
| 53 | -4 | **GPT-6.2 Sol** | high | $0.68 | 21.8x | $0.0312 | 1169 | 1254.8 | **-85.8** | Extrap |  |
| 54 | -1 | **GPT-6 Luna** | non-reasoning | $0.05 | 21.8x | $0.0023 | 1011 | 1099.5 | **-88.5** | Extrap |  |
| 55 | -5 | **GPT-6.2 Sol** | xhigh | $0.78 | 21.8x | $0.0358 | 1174 | 1263.0 | **-89.0** | Extrap |  |
| 56 | -8 | **GPT-6.2 Sol** | low | $0.24 | 21.8x | $0.0110 | 1100 | 1192.8 | **-92.8** | Extrap |  |
| 57 | -19 | **Gemini 4 Carbon** | low | $2.11 | 8.7x | $0.2425 | 1277 | 1376.9 | **-99.9** | Extrap |  |
| 58 | 0 | **GPT-6.2 Sol** | max | $1.17 | 21.8x | $0.0537 | 1179 | 1287.1 | **-108.1** | Obs |  |
| 59 | +4 | **GPT-6 Astra** | high | $3.77 | 17.6x | $0.2142 | 1260 | 1369.5 | **-109.5** | Extrap |  |
| 60 | 0 | **GPT-6.2 Astra** | high | $2.14 | 17.6x | $0.1216 | 1222 | 1335.8 | **-113.8** | Extrap |  |
| 61 | +1 | **GPT-6.2 Astra** | xhigh | $2.55 | 17.6x | $0.1449 | 1232 | 1346.2 | **-114.2** | Extrap |  |
| 62 | +3 | **GPT-6 Astra** | medium | $3.22 | 17.6x | $0.1830 | 1245 | 1360.1 | **-115.1** | Extrap |  |
| 63 | -4 | **GPT-6.2 Astra** | medium | $1.71 | 17.6x | $0.0972 | 1207 | 1322.5 | **-115.5** | Extrap |  |
| 64 | +2 | **GPT-6 Astra** | xhigh | $4.21 | 17.6x | $0.2392 | 1260 | 1376.1 | **-116.1** | Extrap |  |
| 65 | -8 | **GPT-6.2 Astra** | low | $0.75 | 17.6x | $0.0426 | 1153 | 1273.4 | **-120.4** | Extrap |  |
| 66 | -2 | **GPT-6 Astra** | low | $1.78 | 17.6x | $0.1011 | 1201 | 1324.8 | **-123.8** | Extrap |  |
| 67 | +1 | **Gemini 3.8 Flash** | medium | $0.76 | 26.1x | $0.0291 | 1118 | 1250.7 | **-132.7** | Extrap |  |
| 68 | +1 | **Gemini 3.8 Flash** | high | $0.87 | 26.1x | $0.0333 | 1124 | 1258.8 | **-134.8** | Obs |  |
| 69 | +3 | **GPT-6 Astra** | max | $6.84 | 17.6x | $0.3886 | 1270 | 1405.0 | **-135.0** | Obs |  |
| 70 | +1 | **GPT-6 Sol** | max | $2.03 | 21.8x | $0.0931 | 1181 | 1319.9 | **-138.9** | Obs |  |
| 71 | -1 | **GPT-6.2 Astra** | max | $3.89 | 17.6x | $0.2210 | 1232 | 1371.4 | **-139.4** | Obs |  |
| 72 | +8 | **Claude Opus 5** | max | $7.05 | 57.3x | $0.1230 | 1185 | 1336.5 | **-151.5** | Obs |  |
| 73 | +2 | **Claude Fable 5.1** | xhigh | $8.56 | 12.3x | $0.6959 | 1280 | 1439.6 | **-159.6** | Extrap |  |
| 74 | -1 | **Claude Fable 5.1** | high | $6.14 | 12.3x | $0.4992 | 1260 | 1419.9 | **-159.9** | Extrap |  |
| 75 | -1 | **Claude Fable 5.1** | medium | $4.66 | 12.3x | $0.3789 | 1234 | 1403.4 | **-169.4** | Extrap |  |
| 76 | +1 | **Claude Fable 5.1** | max | $10.08 | 12.3x | $0.8195 | 1273 | 1449.4 | **-176.4** | Obs |  |
| 77 | -1 | **Claude Fable 5.1** | low | $3.82 | 12.3x | $0.3106 | 1207 | 1391.6 | **-184.6** | Extrap |  |
| 78 | -11 | **Muse Spark 1.3** | max | $0.66 | 10.1x | $0.0653 | 1113 | 1298.8 | **-185.8** | Obs |  |
| 79 | -1 | **Muse Wonder** | high | $1.29 | 10.1x | $0.1277 | 1091 | 1338.7 | **-247.7** | Extrap |  |
| 80 | -1 | **Muse Wonder** | max | $1.90 | 10.1x | $0.1881 | 1108 | 1361.8 | **-253.8** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API workbook, Subscription workbook, all charts & docs/index.html
```
