# Subscription-Adjusted Tokenomics: Per-Model Value Under SemiAnalysis Subsidies

A companion analysis to the [API-cost study](README.md) evaluating all **80 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **SemiAnalysis's measured monthly API-value-to-price subsidy multiples** (*"Every Plan, Every Model"*) rather than raw API list prices.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, or drag custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the **`$100/month` power-user tier** (`Claude Max $100`, `Google AI Ultra 5x $100`, `ChatGPT Pro 100 $100`, plus `Muse Code Power $50`) and defining each model's **Effective Subscription Cost** as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{SemiAnalysis Subsidy Multiple}}$$

each subscription tier's Pareto frontier is fitted using the unified **$\text{AIC}_c$ monotone-concave selector** ([`frontier.py`](frontier.py): `Semi-Log`, `Generalized Box-Cox Power Law`, and `Shifted Log`). On the `$100/mo` tier, **Semi-Log** wins on $\text{AIC}_c$ (`131.8`) across the **21 non-dominated subscription configurations** with **$R^2 = 0.9752$** (frontier $\text{RMSE} = 19.3$ Elo):

$$\widehat{\text{Subscription Frontier Score}} = 1459.1 + 59.8 \times \ln(\text{Sub-Adjusted Cost})$$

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

Because Anthropic subsidizes `Opus 5.5` **4.7× deeper** than `Fable 5.2` (`57.3×` vs. `12.3×`), Google subsidizes `Neon` **3× deeper** than `Carbon` (`26.1×` vs. `8.7×`, and doubles both at `$200/mo`), and OpenAI's `$20` Plus tier is only `9.3×`, the subscription leaderboard flips completely from raw API pricing. On `$20/mo` and `$200/mo`, where unsubsidized or lightly subsidized top-end `Fable 5.2` creates sharp saturation in log-cost, $\text{AIC}_c$ selects the **Saturating Box-Cox Power Law** ($p < 0$, cutting `$20/mo` frontier RMSE from `39.7` → `27.6` Elo, $\Delta\text{AIC}_c = -8.9$):

| Tier | Selected Frontier Curve ($\text{AIC}_c$) | Key Takeaway | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | Saturating Power ($1578.0 - 198.7 \cdot C^{-0.143}$, $R^2=0.9505$) | `Claude Opus 5.5` (`58.9×`) and `Haiku 5.5` (`46.7×`) dominate while ChatGPT Plus sits at `9.3×` and `Fable 5.2` is unsubsidized | **`Claude Opus 5.5 (xhigh)`** (`+56.4`) | `Opus 5.5 (max)` (`+44.9`), `Claude Haiku 5.5 (low)` (`+44.0`) |
| **`$100/mo`** | Semi-Log ($1459.1 + 59.8 \ln C$, $R^2=0.9752$) | `Opus 5.5` (`57.3×`) crushes `Fable 5.2` (`12.3×`, `#7` at `+11.8`); `Neon` (`26.1×`) crushes `Carbon` (`8.7×`, `-71.5`) | **`Claude Opus 5.5 (xhigh)`** (`+40.3`) | `Opus 5.5 (max)` (`+17.1`), `Gemini 4 Neon (medium)` (`+15.0`) |
| **`$200/mo`** | Saturating Power ($2006.5 - 555.5 \cdot C^{-0.077}$, $R^2=0.9813$) | `Google AI Ultra 20x` doubles Google's subsidy to **`52.2×`**, vaulting `Gemini 4 Neon` into `#1` and `#2` | **`Gemini 4 Neon (medium)`** (`+27.0`) | `Gemini 4 Neon (high)` (`+22.8`), `Claude Opus 5.5 (xhigh)` (`+18.5`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Google** | 15 | -50.3 | **-51.8** | -45.4 | +15.0 |
| **Anthropic** | 26 | -83.1 | **-55.0** | -31.2 | +40.3 |
| **OpenAI** | 33 | -64.2 | **-65.7** | -52.7 | +14.6 |
| **Muse** | 6 | -79.5 | **-111.6** | -92.4 | +13.9 |

---

## Full Subscription-Adjusted Ranking (All 80 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API frontier ranking to the subscription-adjusted frontier ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 80 configurations ranked relative to the Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | +28 | **Claude Opus 5.5** | xhigh | $4.56 | 57.3x | $0.0796 | 1348 | 1307.7 | **+40.3** | Interp | Yes |
| 2 | +47 | **Claude Opus 5.5** | max | $8.08 | 57.3x | $0.1410 | 1359 | 1341.9 | **+17.1** | Obs | Yes |
| 3 | +4 | **Gemini 4 Neon** | medium | $0.89 | 26.1x | $0.0341 | 1272 | 1257.0 | **+15.0** | Extrap | Yes |
| 4 | +34 | **GPT-6 Luna** | low | $0.01 | 21.8x | $0.0005 | 1014 | 999.4 | **+14.6** | Obs | Yes |
| 5 | -4 | **Muse Ember 1.1** | max | $0.03 | 10.1x | $0.0030 | 1125 | 1111.1 | **+13.9** | Obs | Yes |
| 6 | +35 | **Claude Haiku 5.5** | low | $0.02 | 38.4x | $0.0005 | 1020 | 1007.0 | **+13.0** | Extrap | Yes |
| 7 | -5 | **Claude Fable 5.2** | medium | $2.06 | 12.3x | $0.1675 | 1364 | 1352.2 | **+11.8** | Extrap | Yes |
| 8 | -4 | **Muse Ember** | max | $0.02 | 10.1x | $0.0020 | 1098 | 1086.8 | **+11.2** | Obs | Yes |
| 9 | +35 | **Claude Opus 5.5** | high | $2.43 | 57.3x | $0.0424 | 1280 | 1270.1 | **+9.9** | Obs | Yes |
| 10 | -1 | **Gemini 4 Neon** | high | $1.64 | 26.1x | $0.0628 | 1303 | 1293.6 | **+9.4** | Extrap | Yes |
| 11 | -6 | **Claude Fable 5.2** | high | $4.55 | 12.3x | $0.3699 | 1409 | 1399.6 | **+9.4** | Extrap | Yes |
| 12 | -9 | **Claude Fable 5.2** | low | $1.71 | 12.3x | $0.1390 | 1349 | 1341.1 | **+7.9** | Extrap | Yes |
| 13 | -7 | **Muse Ember** | xhigh | $0.02 | 10.1x | $0.0020 | 1086 | 1086.8 | **-0.8** | Extrap |  |
| 14 | +32 | **Claude Opus 5.5** | medium | $1.78 | 57.3x | $0.0311 | 1250 | 1251.5 | **-1.5** | Extrap | Yes |
| 15 | +1 | **GPT-6 Luna** | medium | $0.03 | 21.8x | $0.0014 | 1060 | 1065.1 | **-5.1** | Obs | Yes |
| 16 | +12 | **Gemini 4 Neon** | xhigh | $2.69 | 26.1x | $0.1031 | 1315 | 1323.2 | **-8.2** | Obs |  |
| 17 | -6 | **Gemini 4 Neon** | low | $0.44 | 26.1x | $0.0169 | 1205 | 1214.9 | **-9.9** | Extrap | Yes |
| 18 | +2 | **Gemini 4 Hydrogen** | high | $0.97 | 26.1x | $0.0372 | 1246 | 1262.2 | **-16.2** | Extrap |  |
| 19 | -11 | **GPT-6.1 Terra** | high | $0.28 | 21.8x | $0.0128 | 1182 | 1198.6 | **-16.6** | Interp | Yes |
| 20 | -7 | **Claude Fable 5.2** | xhigh | $7.10 | 12.3x | $0.5772 | 1409 | 1426.2 | **-17.2** | Extrap |  |
| 21 | -9 | **GPT-6.1 Terra** | low | $0.08 | 21.8x | $0.0037 | 1105 | 1123.7 | **-18.7** | Extrap |  |
| 22 | +8 | **Claude Haiku 5.5** | xhigh | $0.27 | 38.4x | $0.0070 | 1141 | 1162.6 | **-21.6** | Extrap | Yes |
| 23 | -4 | **GPT-6 Luna** | high | $0.05 | 21.8x | $0.0023 | 1072 | 1095.6 | **-23.6** | Interp |  |
| 24 | -14 | **GPT-6.1 Terra** | medium | $0.19 | 21.8x | $0.0087 | 1151 | 1175.5 | **-24.5** | Obs | Yes |
| 25 | +14 | **Claude Haiku 5.5** | medium | $0.08 | 38.4x | $0.0021 | 1065 | 1089.9 | **-24.9** | Extrap |  |
| 26 | -12 | **GPT-6.1 Sol** | medium | $0.46 | 21.8x | $0.0211 | 1203 | 1228.3 | **-25.3** | Obs |  |
| 27 | 0 | **Claude Fable 5.2** | max | $12.06 | 12.3x | $0.9805 | 1432 | 1457.9 | **-25.9** | Obs | Yes |
| 28 | +6 | **Gemini 4 Hydrogen** | xhigh | $1.56 | 26.1x | $0.0598 | 1264 | 1290.6 | **-26.6** | Obs |  |
| 29 | +8 | **Claude Haiku 5.5** | high | $0.16 | 38.4x | $0.0042 | 1103 | 1131.3 | **-28.3** | Obs |  |
| 30 | -12 | **GPT-6.1 Sol** | high | $0.65 | 21.8x | $0.0298 | 1219 | 1249.0 | **-30.0** | Interp | Yes |
| 31 | -16 | **GPT-6.1 Terra** | xhigh | $0.43 | 21.8x | $0.0197 | 1194 | 1224.3 | **-30.3** | Interp |  |
| 32 | -6 | **Gemini 4 Hydrogen** | medium | $0.45 | 26.1x | $0.0172 | 1185 | 1216.3 | **-31.3** | Extrap |  |
| 33 | -11 | **GPT-6.1 Sol** | xhigh | $0.77 | 21.8x | $0.0353 | 1226 | 1259.1 | **-33.1** | Interp |  |
| 34 | +17 | **Claude Sonnet 5.5** | xhigh | $2.33 | 42.1x | $0.0553 | 1252 | 1286.0 | **-34.0** | Interp |  |
| 35 | -11 | **GPT-6 Luna** | xhigh | $0.07 | 21.8x | $0.0032 | 1080 | 1115.7 | **-35.7** | Interp |  |
| 36 | -19 | **GPT-6.1 Sol** | low | $0.22 | 21.8x | $0.0101 | 1147 | 1184.2 | **-37.2** | Extrap |  |
| 37 | +8 | **Claude Haiku 5.5** | max | $0.46 | 38.4x | $0.0120 | 1156 | 1194.5 | **-38.5** | Extrap | Yes |
| 38 | -5 | **GPT-6.1 Sol** | max | $1.10 | 21.8x | $0.0505 | 1238 | 1280.5 | **-42.5** | Obs |  |
| 39 | +18 | **Claude Sonnet 5.5** | max | $5.00 | 42.1x | $0.1188 | 1289 | 1331.7 | **-42.7** | Obs |  |
| 40 | -15 | **GPT-6 Luna** | max | $0.11 | 21.8x | $0.0050 | 1100 | 1142.8 | **-42.8** | Obs |  |
| 41 | -10 | **GPT-6.1 Terra** | max | $0.99 | 21.8x | $0.0454 | 1231 | 1274.2 | **-43.2** | Obs |  |
| 42 | 0 | **Gemini 4 Argon** | high | $1.23 | 26.1x | $0.0471 | 1231 | 1276.4 | **-45.4** | Obs |  |
| 43 | +12 | **Claude Opus 5.5** | low | $0.77 | 57.3x | $0.0134 | 1152 | 1201.3 | **-49.3** | Extrap |  |
| 44 | -12 | **GPT-6.2 Sol** | medium | $0.52 | 21.8x | $0.0239 | 1184 | 1235.7 | **-51.7** | Extrap |  |
| 45 | -10 | **GPT-6.2 Sol** | high | $0.68 | 21.8x | $0.0312 | 1199 | 1251.7 | **-52.7** | Extrap |  |
| 46 | +8 | **Claude Sonnet 5.5** | high | $1.07 | 42.1x | $0.0254 | 1185 | 1239.5 | **-54.5** | Obs |  |
| 47 | -7 | **GPT-6.2 Sol** | xhigh | $0.78 | 21.8x | $0.0358 | 1204 | 1259.9 | **-55.9** | Extrap |  |
| 48 | -12 | **GPT-6.2 Sol** | low | $0.24 | 21.8x | $0.0110 | 1128 | 1189.4 | **-61.4** | Extrap |  |
| 49 | -28 | **Gemini 4 Carbon** | high | $2.26 | 8.7x | $0.2598 | 1307 | 1378.5 | **-71.5** | Obs |  |
| 50 | +3 | **Gemini 4 Argon** | medium | $1.48 | 26.1x | $0.0567 | 1213 | 1287.4 | **-74.4** | Extrap |  |
| 51 | -3 | **Gemini 4 Hydrogen** | low | $0.22 | 26.1x | $0.0084 | 1099 | 1173.5 | **-74.5** | Extrap |  |
| 52 | -29 | **Gemini 4 Carbon** | medium | $1.95 | 8.7x | $0.2241 | 1295 | 1369.6 | **-74.6** | Extrap |  |
| 53 | -3 | **GPT-6.2 Sol** | max | $1.17 | 21.8x | $0.0537 | 1209 | 1284.2 | **-75.2** | Obs |  |
| 54 | -7 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 21.8x | $0.0115 | 1110 | 1191.9 | **-81.9** | Extrap |  |
| 55 | -3 | **GPT-6 Luna** | non-reasoning | $0.05 | 21.8x | $0.0023 | 1009 | 1095.6 | **-86.6** | Extrap |  |
| 56 | +9 | **Claude Sonnet 5.5** | medium | $0.54 | 42.1x | $0.0128 | 1110 | 1198.6 | **-88.6** | Extrap |  |
| 57 | +1 | **GPT-6 Astra** | high | $3.82 | 17.6x | $0.2170 | 1267 | 1367.7 | **-100.7** | Extrap |  |
| 58 | +8 | **Claude Sonnet 5.5** | low | $0.37 | 42.1x | $0.0088 | 1072 | 1176.0 | **-104.0** | Extrap |  |
| 59 | -16 | **Gemini 4 Carbon** | low | $2.11 | 8.7x | $0.2425 | 1270 | 1374.3 | **-104.3** | Extrap |  |
| 60 | 0 | **GPT-6 Astra** | medium | $3.27 | 17.6x | $0.1858 | 1252 | 1358.4 | **-106.4** | Extrap |  |
| 61 | +3 | **GPT-6 Astra** | xhigh | $4.27 | 17.6x | $0.2426 | 1267 | 1374.4 | **-107.4** | Extrap |  |
| 62 | 0 | **GPT-6.2 Astra** | high | $2.14 | 17.6x | $0.1216 | 1218 | 1333.1 | **-115.1** | Extrap |  |
| 63 | 0 | **GPT-6.2 Astra** | xhigh | $2.56 | 17.6x | $0.1455 | 1228 | 1343.8 | **-115.8** | Extrap |  |
| 64 | -5 | **GPT-6.2 Astra** | medium | $1.71 | 17.6x | $0.0972 | 1203 | 1319.6 | **-116.6** | Extrap |  |
| 65 | -4 | **GPT-6 Astra** | low | $1.80 | 17.6x | $0.1023 | 1206 | 1322.7 | **-116.7** | Extrap |  |
| 66 | -10 | **GPT-6.2 Astra** | low | $0.76 | 17.6x | $0.0432 | 1147 | 1271.2 | **-124.2** | Extrap |  |
| 67 | +3 | **GPT-6 Astra** | max | $6.93 | 17.6x | $0.3937 | 1277 | 1403.3 | **-126.3** | Obs |  |
| 68 | 0 | **Gemini 3.8 Flash** | medium | $0.76 | 26.1x | $0.0291 | 1116 | 1247.6 | **-131.6** | Extrap |  |
| 69 | 0 | **Gemini 3.8 Flash** | high | $0.87 | 26.1x | $0.0333 | 1122 | 1255.7 | **-133.7** | Obs |  |
| 70 | +1 | **GPT-6 Sol** | max | $2.03 | 21.8x | $0.0931 | 1180 | 1317.1 | **-137.1** | Obs |  |
| 71 | +1 | **GPT-6.2 Astra** | max | $3.89 | 17.6x | $0.2210 | 1228 | 1368.8 | **-140.8** | Obs |  |
| 72 | +8 | **Claude Opus 5** | max | $7.05 | 57.3x | $0.1230 | 1179 | 1333.8 | **-154.8** | Obs |  |
| 73 | +1 | **Claude Fable 5.1** | xhigh | $8.54 | 12.3x | $0.6943 | 1281 | 1437.2 | **-156.2** | Extrap |  |
| 74 | -1 | **Claude Fable 5.1** | high | $6.13 | 12.3x | $0.4984 | 1258 | 1417.4 | **-159.4** | Extrap |  |
| 75 | 0 | **Claude Fable 5.1** | medium | $4.65 | 12.3x | $0.3780 | 1228 | 1400.9 | **-172.9** | Extrap |  |
| 76 | +1 | **Claude Fable 5.1** | max | $10.06 | 12.3x | $0.8179 | 1273 | 1447.0 | **-174.0** | Obs |  |
| 77 | -10 | **Muse Spark 1.3** | max | $0.66 | 10.1x | $0.0653 | 1112 | 1295.9 | **-183.9** | Obs |  |
| 78 | -2 | **Claude Fable 5.1** | low | $3.81 | 12.3x | $0.3098 | 1198 | 1389.0 | **-191.0** | Extrap |  |
| 79 | -1 | **Muse Wonder** | high | $1.30 | 10.1x | $0.1287 | 1084 | 1336.5 | **-252.5** | Extrap |  |
| 80 | -1 | **Muse Wonder** | max | $1.90 | 10.1x | $0.1881 | 1102 | 1359.2 | **-257.2** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API workbook, Subscription workbook, all charts & docs/index.html
```
