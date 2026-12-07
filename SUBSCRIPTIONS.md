# Subscription-Adjusted Tokenomics: Per-Model Value Under Claude, Gemini, ChatGPT & Meta Muse

A companion analysis to the [API-cost study](README.md) evaluating all **79 individual Anthropic, Google, OpenAI, and Meta Muse model/effort configurations** under **empirically measured per-model subscription subsidization** rather than raw API list prices.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, or custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the comparable **`$100/month` power-user tier** (`Claude Max $100`, `ChatGPT Pro 100 $100`, `Google AI Ultra 5x $99.99`, `Meta Muse $100`) and defining each model's **Effective Subscription Cost** as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Model Subsidy Multiplier}}$$

we fit a **Power-Law Frontier Curve** to the **24 non-dominated subscription configurations** ($R^2 = 0.9648$, frontier $\text{RMSE} = 20.6$ Elo) and score all 79 configurations against that frontier.

### Per-Model Subscription Subsidy Multipliers (`$100/mo` Tier = `$23.08/week`)

Measured from public community telemetry ([MulletIQ](https://mulletiq.com), [Wokey AI](https://wokey.ai), Google Developer Forum Antigravity `/usage` tracking, Codex quota tracking, and Meta Muse published token allowances) in [`data/subscription_subsidies.xlsx`](data/subscription_subsidies.xlsx):

| Provider | Model Family | `$20/mo` Mult | `$100/mo` Mult | `$200/mo` Mult | Basis |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5`, `Sonnet 5.5`, `Haiku 5.5` | 35.5× | **54.1×** | 54.0× | MulletIQ / Wokey (`$164/wk` Pro; `$1,248/wk` Max; `$2,494/wk` Ultra) |
| **Anthropic** | `Claude Fable 5.2` (and `5.1`) | 1.0× *(PAYG)* | **27.7×** *(50% cap)* | 27.7× | MulletIQ (`$320/wk` Max / `$640/wk` Ultra at 50% cap) |
| **OpenAI** | `GPT-6.1/6.2 Sol`, `Terra`, `Luna` | 28.2× | **28.2×** | 28.2× | MulletIQ (`$650/wk` Codex Pro 100; linear scaling) |
| **OpenAI** | `GPT-6` / `GPT-6.2 Astra` | 1.0× / 18.8× | **18.8×** | 18.8× | MulletIQ / Codex tracking (~1.5× burn vs. Sol) |
| **Google** | `Gemini 4 Neon`, `Hydrogen`, `Argon`, `3.8 Flash` | 26.0× | **26.0×** | **52.0×** | Antigravity `/usage` (`$1.20/1%` Pro; 5× Ultra 5x; 20× Ultra 20x) |
| **Google** | `Gemini 4 Carbon` | 1.0× *(Ultra)* | **8.7×** | 17.3× | Antigravity `/usage` (`$0.40/1%`; **3× burn vs. Neon**) |
| **Muse (Meta)** | `Muse Ember`, `Muse Spark 1.3` | 21.7× | **26.0×** | 26.0× | Meta Muse (`$20`: 500M tok/wk; `$100`: 3B tok/wk) |
| **Muse (Meta)** | `Muse Wonder` | 1.0× *($50+)* | **26.0×** | 26.0× | Meta Muse Code (Wonder requires `$50+` Power / `$200` Max) |

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity: Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

Because each provider scales quotas and unlocks models differently across price tiers, the top value pick shifts with the tier (full side-by-side table in the `Tier Comparison` sheet of [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx)):

| Tier | Plans Compared | Key Structural Difference | #1 Model vs. Tier Frontier | Frontier Runners-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | Claude Pro, Google AI Pro, ChatGPT Plus, Meta Muse | `Fable 5.2`, `Carbon`, and `Muse Wonder` are excluded/PAYG (`1×`); `Opus 5.5` sits at `35.5×` | **`Claude Opus 5.5 (xhigh)`** (`+58.9`) | `Gemini 4 Neon (high)` (`+48.6`), `Neon (medium)` (`+43.8`) |
| **`$100/mo`** | Claude Max, Google AI Ultra 5x, ChatGPT Pro 100, Meta Muse | `Fable 5.2` unlocks at `27.7×`; `Opus 5.5` jumps to `54.1×`; `Muse Ember` anchors ultra-budget at `26.0×` | **`Muse Ember (max)`** (`+46.3`) | `Claude Fable 5.2 (medium)` (`+35.8`), `Fable 5.2 (low)` (`+34.5`), `Opus 5.5 (xhigh)` (`+23.1`) |
| **`$200/mo`** | Claude Ultra, Google AI Ultra 20x, ChatGPT Pro 200, Muse Code Max | `Google AI Ultra 20x` gives **4× Ultra 5x quota for 2× price**, doubling Google's subsidy to **`52.0×` Neon** | **`Muse Ember (max)`** (`+42.5`) | `Gemini 4 Neon (medium)` (`+30.5`), `Neon (high)` (`+21.4`), `Fable 5.2 (medium)` (`+16.2`) |

---

## Provider Summary (`$100/mo` Tier vs. Frontier)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | -70.2 | **-44.8** | -17.0 | +35.8 |
| **Google** | 15 | -40.5 | **-60.7** | -53.3 | +17.2 |
| **OpenAI** | 33 | -56.6 | **-63.0** | -32.3 | -2.0 |
| **Muse** | 5 | -82.9 | **-83.2** | -115.6 | +46.3 |

---

## Full Subscription-Adjusted Ranking (All 79 Configurations, `$100/mo` Tier)

`Δ Rank` is the rank change moving from the 4-provider API frontier ranking to the subscription-adjusted frontier ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 79 configurations ranked relative to the Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | 0 | **Muse Ember** | max | $0.02 | 26.0x | $0.0008 | 1097 | 1050.7 | **+46.3** | Obs | Yes |
| 2 | 0 | **Claude Fable 5.2** | medium | $2.81 | 27.7x | $0.1013 | 1365 | 1329.2 | **+35.8** | Extrap | Yes |
| 3 | +1 | **Muse Ember** | xhigh | $0.02 | 26.0x | $0.0008 | 1086 | 1050.7 | **+35.3** | Extrap |  |
| 4 | -1 | **Claude Fable 5.2** | low | $2.32 | 27.7x | $0.0837 | 1350 | 1315.5 | **+34.5** | Extrap | Yes |
| 5 | +17 | **Claude Opus 5.5** | xhigh | $4.49 | 54.1x | $0.0830 | 1338 | 1314.9 | **+23.1** | Interp | Yes |
| 6 | -1 | **Claude Fable 5.2** | high | $6.44 | 27.7x | $0.2322 | 1412 | 1391.9 | **+20.1** | Extrap | Yes |
| 7 | -1 | **Gemini 4 Neon** | medium | $0.89 | 26.0x | $0.0342 | 1272 | 1254.8 | **+17.2** | Extrap | Yes |
| 8 | +25 | **Claude Opus 5.5** | high | $2.21 | 54.1x | $0.0409 | 1276 | 1266.4 | **+9.6** | Obs | Yes |
| 9 | -2 | **Gemini 4 Neon** | high | $1.70 | 26.0x | $0.0654 | 1302 | 1298.2 | **+3.8** | Extrap | Yes |
| 10 | +29 | **Claude Opus 5.5** | medium | $1.59 | 54.1x | $0.0294 | 1245 | 1245.0 | **+0.0** | Extrap | Yes |
| 11 | +27 | **Claude Haiku 5.5** | xhigh | $0.27 | 54.1x | $0.0050 | 1141 | 1141.5 | **-0.5** | Extrap | Yes |
| 12 | 0 | **GPT-6 Luna** | low | $0.01 | 28.2x | $0.0004 | 1016 | 1018.0 | **-2.0** | Obs | Yes |
| 13 | -4 | **GPT-6.1 Terra** | high | $0.31 | 28.2x | $0.0110 | 1183 | 1185.3 | **-2.3** | Interp | Yes |
| 14 | +22 | **Claude Haiku 5.5** | low | $0.02 | 54.1x | $0.0004 | 1017 | 1019.7 | **-2.7** | Extrap | Yes |
| 15 | -7 | **Gemini 4 Neon** | low | $0.43 | 26.0x | $0.0165 | 1206 | 1209.3 | **-3.3** | Extrap | Yes |
| 16 | -5 | **GPT-6.1 Sol** | medium | $0.50 | 28.2x | $0.0177 | 1207 | 1213.6 | **-6.6** | Obs | Yes |
| 17 | -4 | **GPT-6.1 Terra** | medium | $0.20 | 28.2x | $0.0071 | 1153 | 1160.6 | **-7.6** | Obs | Yes |
| 18 | -3 | **GPT-6.1 Terra** | low | $0.09 | 28.2x | $0.0032 | 1109 | 1118.2 | **-9.2** | Extrap | Yes |
| 19 | +22 | **Claude Haiku 5.5** | medium | $0.07 | 54.1x | $0.0013 | 1063 | 1074.3 | **-11.3** | Extrap |  |
| 20 | +26 | **Claude Sonnet 5.5** | xhigh | $2.00 | 54.1x | $0.0370 | 1248 | 1259.8 | **-11.8** | Interp |  |
| 21 | -11 | **Gemini 4 Hydrogen** | high | $0.91 | 26.0x | $0.0350 | 1244 | 1256.2 | **-12.2** | Extrap |  |
| 22 | +22 | **Claude Haiku 5.5** | high | $0.16 | 54.1x | $0.0030 | 1102 | 1114.3 | **-12.3** | Obs | Yes |
| 23 | -6 | **GPT-6.1 Terra** | xhigh | $0.47 | 28.2x | $0.0167 | 1196 | 1209.9 | **-13.9** | Interp |  |
| 24 | +26 | **Claude Opus 5.5** | max | $8.54 | 54.1x | $0.1579 | 1348 | 1362.1 | **-14.1** | Obs |  |
| 25 | -7 | **GPT-6.1 Sol** | low | $0.23 | 28.2x | $0.0082 | 1153 | 1168.3 | **-15.3** | Extrap |  |
| 26 | +22 | **Claude Sonnet 5.5** | high | $0.86 | 54.1x | $0.0159 | 1190 | 1207.0 | **-17.0** | Obs | Yes |
| 27 | +20 | **Claude Haiku 5.5** | max | $0.48 | 54.1x | $0.0089 | 1156 | 1173.0 | **-17.0** | Extrap | Yes |
| 28 | -4 | **GPT-6 Luna** | medium | $0.04 | 28.2x | $0.0014 | 1061 | 1078.6 | **-17.6** | Obs |  |
| 29 | -15 | **Claude Fable 5.2** | xhigh | $10.28 | 27.7x | $0.3707 | 1412 | 1429.6 | **-17.6** | Extrap |  |
| 30 | -11 | **GPT-6.1 Sol** | high | $0.76 | 28.2x | $0.0270 | 1221 | 1239.6 | **-18.6** | Interp | Yes |
| 31 | -6 | **GPT-6.2 Sol** | medium | $0.47 | 28.2x | $0.0167 | 1189 | 1209.9 | **-20.9** | Extrap |  |
| 32 | -16 | **Gemini 4 Neon** | xhigh | $2.85 | 26.0x | $0.1096 | 1314 | 1334.9 | **-20.9** | Obs |  |
| 33 | -13 | **Gemini 4 Hydrogen** | medium | $0.41 | 26.0x | $0.0158 | 1184 | 1206.5 | **-22.5** | Extrap | Yes |
| 34 | -7 | **GPT-6.2 Sol** | high | $0.63 | 28.2x | $0.0224 | 1204 | 1227.8 | **-23.8** | Extrap |  |
| 35 | -5 | **GPT-6 Luna** | high | $0.06 | 28.2x | $0.0021 | 1073 | 1098.0 | **-25.0** | Interp |  |
| 36 | -8 | **GPT-6.1 Sol** | xhigh | $0.94 | 28.2x | $0.0334 | 1228 | 1253.2 | **-25.2** | Interp |  |
| 37 | -8 | **GPT-6.2 Sol** | xhigh | $0.72 | 28.2x | $0.0256 | 1209 | 1236.1 | **-27.1** | Extrap | Yes |
| 38 | -17 | **Gemini 4 Hydrogen** | xhigh | $1.50 | 26.0x | $0.0577 | 1262 | 1289.6 | **-27.6** | Obs |  |
| 39 | -8 | **GPT-6.2 Sol** | low | $0.21 | 28.2x | $0.0075 | 1135 | 1163.3 | **-28.3** | Extrap |  |
| 40 | -8 | **GPT-6 Luna** | max | $0.11 | 28.2x | $0.0039 | 1100 | 1128.5 | **-28.5** | Obs |  |
| 41 | -4 | **GPT-6 Luna** | xhigh | $0.08 | 28.2x | $0.0028 | 1080 | 1112.3 | **-32.3** | Interp |  |
| 42 | -8 | **GPT-6.1 Terra** | max | $1.14 | 28.2x | $0.0405 | 1232 | 1265.7 | **-33.7** | Obs |  |
| 43 | +10 | **Claude Sonnet 5.5** | max | $4.56 | 54.1x | $0.0843 | 1281 | 1316.0 | **-35.0** | Obs |  |
| 44 | -9 | **Claude Fable 5.2** | max | $17.89 | 27.7x | $0.6451 | 1435 | 1476.7 | **-41.7** | Obs | Yes |
| 45 | -5 | **GPT-6.1 Sol** | max | $1.45 | 28.2x | $0.0515 | 1238 | 1281.8 | **-43.8** | Obs |  |
| 46 | +8 | **Claude Opus 5.5** | low | $0.66 | 54.1x | $0.0122 | 1144 | 1191.3 | **-47.3** | Extrap |  |
| 47 | -4 | **GPT-6.2 Sol** | max | $1.10 | 28.2x | $0.0390 | 1214 | 1263.4 | **-49.4** | Obs |  |
| 48 | -6 | **Gemini 4 Argon** | high | $1.41 | 26.0x | $0.0542 | 1232 | 1285.3 | **-53.3** | Obs |  |
| 49 | +8 | **Claude Sonnet 5.5** | medium | $0.42 | 54.1x | $0.0078 | 1112 | 1165.5 | **-53.5** | Extrap |  |
| 50 | -1 | **Gemini 4 Hydrogen** | low | $0.19 | 26.0x | $0.0073 | 1100 | 1162.2 | **-62.2** | Extrap |  |
| 51 | 0 | **GPT-6.1 Terra** | non-reasoning | $0.27 | 28.2x | $0.0096 | 1114 | 1177.4 | **-63.4** | Extrap |  |
| 52 | +13 | **Claude Sonnet 5.5** | low | $0.28 | 54.1x | $0.0052 | 1074 | 1143.4 | **-69.4** | Extrap |  |
| 53 | -1 | **Gemini 4 Argon** | medium | $1.71 | 26.0x | $0.0658 | 1214 | 1298.6 | **-84.6** | Extrap |  |
| 54 | +1 | **GPT-6 Luna** | non-reasoning | $0.06 | 28.2x | $0.0021 | 1011 | 1098.0 | **-87.0** | Extrap |  |
| 55 | -29 | **Gemini 4 Carbon** | medium | $2.43 | 8.7x | $0.2803 | 1293 | 1406.8 | **-113.8** | Extrap |  |
| 56 | -33 | **Gemini 4 Carbon** | high | $2.84 | 8.7x | $0.3276 | 1305 | 1419.4 | **-114.4** | Obs |  |
| 57 | +9 | **Muse Spark 1.3** | max | $0.58 | 26.0x | $0.0223 | 1112 | 1227.6 | **-115.6** | Obs |  |
| 58 | -2 | **GPT-6.2 Astra** | low | $0.88 | 18.8x | $0.0469 | 1157 | 1275.5 | **-118.5** | Extrap |  |
| 59 | -1 | **GPT-6.2 Astra** | medium | $2.06 | 18.8x | $0.1097 | 1211 | 1335.0 | **-124.0** | Extrap |  |
| 60 | 0 | **GPT-6.2 Astra** | high | $2.61 | 18.8x | $0.1390 | 1226 | 1352.4 | **-126.4** | Extrap |  |
| 61 | 0 | **GPT-6 Astra** | low | $2.25 | 18.8x | $0.1198 | 1213 | 1341.4 | **-128.4** | Extrap |  |
| 62 | -3 | **GPT-6 Astra** | high | $4.93 | 18.8x | $0.2625 | 1272 | 1401.6 | **-129.6** | Extrap |  |
| 63 | 0 | **GPT-6.2 Astra** | xhigh | $3.14 | 18.8x | $0.1672 | 1236 | 1366.4 | **-130.4** | Extrap |  |
| 64 | -2 | **GPT-6 Astra** | medium | $4.19 | 18.8x | $0.2231 | 1257 | 1388.7 | **-131.7** | Extrap |  |
| 65 | +4 | **GPT-6 Sol** | max | $2.14 | 28.2x | $0.0760 | 1176 | 1308.6 | **-132.6** | Obs |  |
| 66 | +2 | **Gemini 3.8 Flash** | medium | $0.81 | 26.0x | $0.0312 | 1114 | 1248.7 | **-134.7** | Extrap |  |
| 67 | +3 | **Claude Fable 5.1** | high | $6.51 | 27.7x | $0.2348 | 1256 | 1392.7 | **-136.7** | Extrap |  |
| 68 | +4 | **Gemini 3.8 Flash** | high | $0.93 | 26.0x | $0.0358 | 1120 | 1257.7 | **-137.7** | Obs |  |
| 69 | -5 | **GPT-6 Astra** | xhigh | $5.54 | 18.8x | $0.2950 | 1272 | 1410.9 | **-138.9** | Extrap |  |
| 70 | +3 | **Claude Fable 5.1** | xhigh | $9.20 | 27.7x | $0.3318 | 1280 | 1420.5 | **-140.5** | Extrap |  |
| 71 | -26 | **Gemini 4 Carbon** | low | $2.64 | 8.7x | $0.3045 | 1269 | 1413.5 | **-144.5** | Extrap |  |
| 72 | +2 | **Claude Fable 5.1** | medium | $4.87 | 27.7x | $0.1756 | 1225 | 1370.2 | **-145.2** | Extrap |  |
| 73 | +3 | **Claude Fable 5.1** | low | $3.95 | 27.7x | $0.1424 | 1194 | 1354.3 | **-160.3** | Extrap |  |
| 74 | +1 | **Claude Fable 5.1** | max | $10.92 | 27.7x | $0.3938 | 1272 | 1434.6 | **-162.6** | Obs |  |
| 75 | -8 | **GPT-6.2 Astra** | max | $4.88 | 18.8x | $0.2599 | 1236 | 1400.8 | **-164.8** | Obs |  |
| 76 | -5 | **GPT-6 Astra** | max | $9.21 | 18.8x | $0.4904 | 1282 | 1453.1 | **-171.1** | Obs |  |
| 77 | 0 | **Muse Wonder** | high | $1.17 | 26.0x | $0.0450 | 1087 | 1272.8 | **-185.8** | Extrap |  |
| 78 | +1 | **Claude Opus 5** | max | $9.68 | 54.1x | $0.1790 | 1179 | 1371.6 | **-192.6** | Obs |  |
| 79 | -1 | **Muse Wonder** | max | $1.75 | 26.0x | $0.0673 | 1104 | 1300.2 | **-196.2** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py   # Rebuilds API workbook, Subscription workbook, all charts & docs/index.html
```
