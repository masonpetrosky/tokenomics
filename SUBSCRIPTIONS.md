# Subscription-Adjusted Tokenomics: Per-Model Value Under Claude, Gemini & ChatGPT Subscriptions

A companion analysis to the [API-cost study](README.md) evaluating all **74 individual Anthropic, Google, and OpenAI model/effort configurations** under **empirically measured per-model subscription subsidization** rather than raw API list prices.

> **Interactive Explorer:** Test `$20/mo`, `$100/mo`, `$200/mo`, or custom subsidy sliders live at [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/).

Because AI labs do **not** subsidize all of their own models equally—Anthropic subsidizes `Claude Opus 5.5` roughly **2× deeper** than `Claude Fable 5.2`, Google burns quota **3× faster** on `Gemini 4 Carbon` than `Gemini 4 Neon`, and OpenAI burns quota **~1.5× faster** on `GPT-6 / 6.2 Astra` than `GPT-6.1 / 6.2 Sol`—the intelligence-per-dollar ranking shifts dramatically once you move from API billing to flat-rate subscriptions.

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the comparable **`$100/month` power-user tier** (`Claude Max $100`, `ChatGPT Pro 100 $100`, `Google AI Ultra 5x $99.99`, where every flagship model is natively unlocked) and defining each model's **Effective Subscription Cost** as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Model Subsidy Multiplier}}$$

we fit a **Power-Law Frontier Curve** to the **26 non-dominated subscription configurations** ($R^2 = 0.9747$, frontier $\text{RMSE} = 18.1$ Elo) and score all 74 configurations against that frontier:

$$\widehat{\text{Subscription Frontier Score}} = 454.6 + 1062.2 \times (\text{Sub-Adjusted Cost})^{0.0841}$$

### Per-Model Subscription Subsidy Multipliers (`$100/mo` Tier = `$23.08/week`)

Measured from public community telemetry ([MulletIQ](https://mulletiq.com), [Wokey AI](https://wokey.ai), Google Developer Forum Antigravity `/usage` tracking, and Codex quota tracking) in [`data/subscription_subsidies.xlsx`](data/subscription_subsidies.xlsx):

| Provider | Model Family | `$100/mo` Weekly API-Eq | Subsidy Multiplier | Effective Cents / API $ | Basis |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5`, `Sonnet 5.5`, `Haiku 5.5` | $1,248 / wk | **54.1×** | **1.85¢** | MulletIQ / Wokey (`$1,248/wk` on Max; `$2,494/wk` on Ultra) |
| **Anthropic** | `Claude Fable 5.2` (and `5.1`) | $320 / wk *(50% cap)* | **27.7×** *(marginal)* | **3.61¢** | MulletIQ (`$320/wk` on Max / `$640/wk` on Ultra, capped at 50% of weekly pool) |
| **OpenAI** | `GPT-6.1/6.2 Sol`, `Terra`, `Luna` | $650 / wk | **28.2×** | **3.55¢** | MulletIQ (updated `$650/wk` Codex Pro 100 allowance) |
| **OpenAI** | `GPT-6` / `GPT-6.2 Astra` | $433 / wk | **18.8×** | **5.33¢** | MulletIQ / Codex tracking (~1.5× quota burn vs. Sol post-Nov 26 metering fix) |
| **Google** | `Gemini 4 Neon`, `Hydrogen`, `Argon`, `3.8 Flash` | $600 / wk | **26.0×** | **3.85¢** | Antigravity `/usage` telemetry (`$1.20` per 1% on Pro × 5× Ultra) |
| **Google** | `Gemini 4 Carbon` | $200 / wk | **8.7×** | **11.54¢** | Antigravity `/usage` telemetry (`$0.40` per 1% on Pro × 5×; **3× burn vs. Neon**) |

> **Tier Sensitivity Note:** See the dedicated **`$20/mo` vs. `$100/mo` vs. `$200/mo`** comparison directly below—moving from `$100` to `$200` flips the `#1` value model from `Claude Fable 5.2` to `Gemini 4 Neon`.

---

## Tier Sensitivity: `$20/mo` vs. `$100/mo` vs. `$200/mo`

![Subscription Tier Sensitivity: Top 10 Models across $20, $100, and $200 tiers](outputs/subscription_tier_comparison.png)

Because each provider scales quotas and unlocks models differently across price tiers, the top value pick depends on which tier you buy (full side-by-side table in the `Tier Comparison` sheet of [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx)):

| Tier | Plans Compared | Key Structural Difference | #1 Model vs. Tier Frontier | Runner-Up |
| --- | --- | --- | --- | --- |
| **`$20/mo`** | Claude Pro (`$20`), Google AI Pro (`$19.99`), ChatGPT Plus (`$20`) | `Claude Fable 5.2` & `Gemini 4 Carbon` are excluded/PAYG (`1×`); `Claude Opus 5.5` sits at `35.5×` | **`Claude Opus 5.5 (xhigh)`** (`+63.0`) | `Gemini 4 Neon (high)` (`+54.6`) |
| **`$100/mo`** | Claude Max (`$100`), Google AI Ultra 5x (`$99.99`), ChatGPT Pro 100 (`$100`) | `Claude Fable 5.2` unlocks at `27.7×`; `Opus 5.5` jumps to `54.1×`; `Carbon` unlocks at `8.7×` | **`Claude Fable 5.2 (medium)`** (`+34.3`) | `Claude Fable 5.2 (low)` (`+33.3`) |
| **`$200/mo`** | Claude Ultra (`$200`), Google AI Ultra 20x (`$199.99`), ChatGPT Pro 200 (`$200`) | `Google AI Ultra 20x` gives **4× Ultra 5x quota for 2× price**, doubling Google's subsidy to **`52.0×` Neon** (`17.3×` Carbon) | **`Gemini 4 Neon (medium)`** (`+37.3`) | `GPT-6 Luna (low)` (`+29.8`) / `Gemini 4 Neon (high)` (`+25.8`) |

---

## Key Takeaways & Biggest Shifts vs. API Pricing

1. **Consistent Effort-Tier Ordering Across Both Analyses:** Fitting the Pareto frontier on both datasets removes the curve-shape artifact: `Claude Fable 5.2 (medium)` (`#1`, `+34.3`) and `low` (`#2`, `+33.3`) beat `high` (`#4`, `+18.0`), and `Gemini 4 Neon (medium)` (`#5`, `+17.8`) beats `high` (`#10`, `+3.0`) in both API and Subscription rankings.
2. **`Claude Opus 5.5` & `Haiku 5.5` Surge Into the Top 10:** Powered by Anthropic's `54.1×` standard-pool subsidy (nearly 2× Fable's `27.7×` marginal subsidy):
   - `Claude Opus 5.5 (xhigh)` jumps **+17 spots** to **`#3` (`+21.9` Elo, `$0.083` sub-cost)** — slotting right between `Fable 5.2 (low)` and `Fable 5.2 (high)`.
   - `Claude Opus 5.5 (high)` jumps **+23 spots** to **`#8` (`+9.8` Elo)**, and `Claude Haiku 5.5 (low)` / `(xhigh)` each jump **+27 spots** into the top 10 (`#7` and `#9`).
3. **`Gemini 4 Carbon` Collapses 25–33 Spots:** Under Google's **3× Antigravity quota weight** (`8.7×` subsidy vs. `Neon`'s `26.0×`), `Carbon (high)` plunges **-33 spots** (`#21 → #54`, `-116.6` Elo behind the frontier) and `Carbon (medium)` drops **-29 spots** (`#24 → #53`, `-116.0` Elo). Meanwhile, `Gemini 4 Neon (medium)` stays elite at **`#5` (`+17.8`)**.
4. **Anthropic Takes #1 Overall Provider Under Subscriptions:**
   - **Anthropic:** Mean `-43.1` Elo vs. frontier (median `-15.1`), improving by `+27.1` Elo from API (`-70.2`).
   - **OpenAI:** Mean `-60.1` Elo (median `-25.8`).
   - **Google:** Mean `-60.6` Elo (median `-53.8`), dropping from `#1` on API (`-40.5`) due to `Carbon`'s 3× burn weight.

---

## Provider Summary (API vs. Subscription Frontier Distance)

| Provider | Configs | API Mean vs. Frontier | Sub Mean vs. Frontier | Sub Median vs. Frontier | Sub Max vs. Frontier |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | -70.2 | **-43.1** | -15.1 | +34.3 |
| **OpenAI** | 33 | -56.6 | **-60.1** | -25.8 | +17.0 |
| **Google** | 15 | -40.5 | **-60.6** | -53.8 | +17.8 |

---

## Full Subscription-Adjusted Ranking (All 74 Configurations)

`Δ Rank` is the rank change moving from the 3-provider API frontier ranking to the subscription-adjusted frontier ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Tier Comparison`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 74 configurations ranked relative to the Subscription Frontier</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | 0 | **Claude Fable 5.2** | medium | $2.81 | 27.7x | $0.1013 | 1365 | 1330.7 | **+34.3** | Extrap | Yes |
| 2 | 0 | **Claude Fable 5.2** | low | $2.32 | 27.7x | $0.0837 | 1350 | 1316.7 | **+33.3** | Extrap | Yes |
| 3 | +17 | **Claude Opus 5.5** | xhigh | $4.49 | 54.1x | $0.0830 | 1338 | 1316.1 | **+21.9** | Interp | Yes |
| 4 | -1 | **Claude Fable 5.2** | high | $6.44 | 27.7x | $0.2322 | 1412 | 1394.0 | **+18.0** | Extrap | Yes |
| 5 | -1 | **Gemini 4 Neon** | medium | $0.89 | 26.0x | $0.0342 | 1272 | 1254.2 | **+17.8** | Extrap | Yes |
| 6 | +4 | **GPT-6 Luna** | low | $0.01 | 28.2x | $0.0004 | 1016 | 999.0 | **+17.0** | Obs | Yes |
| 7 | +27 | **Claude Haiku 5.5** | low | $0.02 | 54.1x | $0.0004 | 1017 | 1000.9 | **+16.1** | Extrap | Yes |
| 8 | +23 | **Claude Opus 5.5** | high | $2.21 | 54.1x | $0.0409 | 1276 | 1266.2 | **+9.8** | Obs | Yes |
| 9 | +27 | **Claude Haiku 5.5** | xhigh | $0.27 | 54.1x | $0.0050 | 1141 | 1134.6 | **+6.4** | Extrap | Yes |
| 10 | -5 | **Gemini 4 Neon** | high | $1.70 | 26.0x | $0.0654 | 1302 | 1299.0 | **+3.0** | Extrap | Yes |
| 11 | -4 | **GPT-6.1 Terra** | high | $0.31 | 28.2x | $0.0110 | 1183 | 1181.4 | **+1.6** | Interp | Yes |
| 12 | +27 | **Claude Haiku 5.5** | medium | $0.07 | 54.1x | $0.0013 | 1063 | 1061.6 | **+1.4** | Extrap | Yes |
| 13 | +24 | **Claude Opus 5.5** | medium | $1.59 | 54.1x | $0.0294 | 1245 | 1244.1 | **+0.9** | Extrap | Yes |
| 14 | -1 | **GPT-6.1 Terra** | low | $0.09 | 28.2x | $0.0032 | 1109 | 1109.6 | **-0.6** | Extrap | Yes |
| 15 | -9 | **Gemini 4 Neon** | low | $0.43 | 26.0x | $0.0165 | 1206 | 1206.7 | **-0.7** | Extrap | Yes |
| 16 | -5 | **GPT-6.1 Terra** | medium | $0.20 | 28.2x | $0.0071 | 1153 | 1155.1 | **-2.1** | Obs | Yes |
| 17 | +25 | **Claude Haiku 5.5** | high | $0.16 | 54.1x | $0.0030 | 1102 | 1105.3 | **-3.3** | Obs | Yes |
| 18 | -9 | **GPT-6.1 Sol** | medium | $0.50 | 28.2x | $0.0177 | 1207 | 1211.2 | **-4.2** | Obs | Yes |
| 19 | +3 | **GPT-6 Luna** | medium | $0.04 | 28.2x | $0.0014 | 1061 | 1066.4 | **-5.4** | Obs |  |
| 20 | -4 | **GPT-6.1 Sol** | low | $0.23 | 28.2x | $0.0082 | 1153 | 1163.4 | **-10.4** | Extrap |  |
| 21 | -6 | **GPT-6.1 Terra** | xhigh | $0.47 | 28.2x | $0.0167 | 1196 | 1207.3 | **-11.3** | Interp |  |
| 22 | +22 | **Claude Sonnet 5.5** | xhigh | $2.00 | 54.1x | $0.0370 | 1248 | 1259.4 | **-11.4** | Interp |  |
| 23 | -15 | **Gemini 4 Hydrogen** | high | $0.91 | 26.0x | $0.0350 | 1244 | 1255.7 | **-11.7** | Extrap |  |
| 24 | +21 | **Claude Haiku 5.5** | max | $0.48 | 54.1x | $0.0089 | 1156 | 1168.4 | **-12.4** | Extrap | Yes |
| 25 | +21 | **Claude Sonnet 5.5** | high | $0.86 | 54.1x | $0.0159 | 1190 | 1204.3 | **-14.3** | Obs | Yes |
| 26 | +2 | **GPT-6 Luna** | high | $0.06 | 28.2x | $0.0021 | 1073 | 1087.6 | **-14.6** | Interp | Yes |
| 27 | +21 | **Claude Opus 5.5** | max | $8.54 | 54.1x | $0.1579 | 1348 | 1364.0 | **-16.0** | Obs |  |
| 28 | -11 | **GPT-6.1 Sol** | high | $0.76 | 28.2x | $0.0270 | 1221 | 1238.4 | **-17.4** | Interp | Yes |
| 29 | -6 | **GPT-6.2 Sol** | medium | $0.47 | 28.2x | $0.0167 | 1189 | 1207.3 | **-18.3** | Extrap |  |
| 30 | -18 | **Claude Fable 5.2** | xhigh | $10.28 | 27.7x | $0.3707 | 1412 | 1431.7 | **-19.7** | Extrap |  |
| 31 | -13 | **Gemini 4 Hydrogen** | medium | $0.41 | 26.0x | $0.0158 | 1184 | 1203.7 | **-19.7** | Extrap | Yes |
| 32 | -2 | **GPT-6 Luna** | max | $0.11 | 28.2x | $0.0039 | 1100 | 1120.7 | **-20.7** | Obs |  |
| 33 | -8 | **GPT-6.2 Sol** | high | $0.63 | 28.2x | $0.0224 | 1204 | 1226.1 | **-22.1** | Extrap |  |
| 34 | -20 | **Gemini 4 Neon** | xhigh | $2.85 | 26.0x | $0.1096 | 1314 | 1336.5 | **-22.5** | Obs |  |
| 35 | -6 | **GPT-6.2 Sol** | low | $0.21 | 28.2x | $0.0075 | 1135 | 1158.0 | **-23.0** | Extrap |  |
| 36 | -1 | **GPT-6 Luna** | xhigh | $0.08 | 28.2x | $0.0028 | 1080 | 1103.1 | **-23.1** | Interp | Yes |
| 37 | -11 | **GPT-6.1 Sol** | xhigh | $0.94 | 28.2x | $0.0334 | 1228 | 1252.5 | **-24.5** | Interp |  |
| 38 | -11 | **GPT-6.2 Sol** | xhigh | $0.72 | 28.2x | $0.0256 | 1209 | 1234.8 | **-25.8** | Extrap | Yes |
| 39 | -20 | **Gemini 4 Hydrogen** | xhigh | $1.50 | 26.0x | $0.0577 | 1262 | 1290.1 | **-28.1** | Obs |  |
| 40 | -8 | **GPT-6.1 Terra** | max | $1.14 | 28.2x | $0.0405 | 1232 | 1265.6 | **-33.6** | Obs |  |
| 41 | +10 | **Claude Sonnet 5.5** | max | $4.56 | 54.1x | $0.0843 | 1281 | 1317.2 | **-36.2** | Obs |  |
| 42 | -9 | **Claude Fable 5.2** | max | $17.89 | 27.7x | $0.6451 | 1435 | 1478.4 | **-43.4** | Obs | Yes |
| 43 | +9 | **Claude Opus 5.5** | low | $0.66 | 54.1x | $0.0122 | 1144 | 1187.8 | **-43.8** | Extrap |  |
| 44 | -6 | **GPT-6.1 Sol** | max | $1.45 | 28.2x | $0.0515 | 1238 | 1282.1 | **-44.1** | Obs |  |
| 45 | +10 | **Claude Sonnet 5.5** | medium | $0.42 | 54.1x | $0.0078 | 1112 | 1160.4 | **-48.4** | Extrap |  |
| 46 | -5 | **GPT-6.2 Sol** | max | $1.10 | 28.2x | $0.0390 | 1214 | 1263.1 | **-49.1** | Obs |  |
| 47 | -7 | **Gemini 4 Argon** | high | $1.41 | 26.0x | $0.0542 | 1232 | 1285.8 | **-53.8** | Obs |  |
| 48 | -1 | **Gemini 4 Hydrogen** | low | $0.19 | 26.0x | $0.0073 | 1100 | 1156.8 | **-56.8** | Extrap |  |
| 49 | 0 | **GPT-6.1 Terra** | non-reasoning | $0.27 | 28.2x | $0.0096 | 1114 | 1173.0 | **-59.0** | Extrap |  |
| 50 | +13 | **Claude Sonnet 5.5** | low | $0.28 | 54.1x | $0.0052 | 1074 | 1136.7 | **-62.7** | Extrap |  |
| 51 | +2 | **GPT-6 Luna** | non-reasoning | $0.06 | 28.2x | $0.0021 | 1011 | 1087.6 | **-76.6** | Extrap |  |
| 52 | -2 | **Gemini 4 Argon** | medium | $1.71 | 26.0x | $0.0658 | 1214 | 1299.4 | **-85.4** | Extrap |  |
| 53 | -29 | **Gemini 4 Carbon** | medium | $2.43 | 8.7x | $0.2803 | 1293 | 1409.0 | **-116.0** | Extrap |  |
| 54 | -33 | **Gemini 4 Carbon** | high | $2.84 | 8.7x | $0.3276 | 1305 | 1421.6 | **-116.6** | Obs |  |
| 55 | -1 | **GPT-6.2 Astra** | low | $0.88 | 18.8x | $0.0469 | 1157 | 1275.6 | **-118.6** | Extrap |  |
| 56 | 0 | **GPT-6.2 Astra** | medium | $2.06 | 18.8x | $0.1097 | 1211 | 1336.5 | **-125.5** | Extrap |  |
| 57 | +1 | **GPT-6.2 Astra** | high | $2.61 | 18.8x | $0.1390 | 1226 | 1354.3 | **-128.3** | Extrap |  |
| 58 | +1 | **GPT-6 Astra** | low | $2.25 | 18.8x | $0.1198 | 1213 | 1343.1 | **-130.1** | Extrap |  |
| 59 | -2 | **GPT-6 Astra** | high | $4.93 | 18.8x | $0.2625 | 1272 | 1403.7 | **-131.7** | Extrap |  |
| 60 | +1 | **GPT-6.2 Astra** | xhigh | $3.14 | 18.8x | $0.1672 | 1236 | 1368.4 | **-132.4** | Extrap |  |
| 61 | +5 | **GPT-6 Sol** | max | $2.14 | 28.2x | $0.0760 | 1176 | 1309.7 | **-133.7** | Obs |  |
| 62 | -2 | **GPT-6 Astra** | medium | $4.19 | 18.8x | $0.2231 | 1257 | 1390.8 | **-133.8** | Extrap |  |
| 63 | +2 | **Gemini 3.8 Flash** | medium | $0.81 | 26.0x | $0.0312 | 1114 | 1247.9 | **-133.9** | Extrap |  |
| 64 | +5 | **Gemini 3.8 Flash** | high | $0.93 | 26.0x | $0.0358 | 1120 | 1257.2 | **-137.2** | Obs |  |
| 65 | +2 | **Claude Fable 5.1** | high | $6.51 | 27.7x | $0.2348 | 1256 | 1394.9 | **-138.9** | Extrap |  |
| 66 | -4 | **GPT-6 Astra** | xhigh | $5.54 | 18.8x | $0.2950 | 1272 | 1413.1 | **-141.1** | Extrap |  |
| 67 | +3 | **Claude Fable 5.1** | xhigh | $9.20 | 27.7x | $0.3318 | 1280 | 1422.6 | **-142.6** | Extrap |  |
| 68 | -25 | **Gemini 4 Carbon** | low | $2.64 | 8.7x | $0.3045 | 1269 | 1415.7 | **-146.7** | Extrap |  |
| 69 | +2 | **Claude Fable 5.1** | medium | $4.87 | 27.7x | $0.1756 | 1225 | 1372.2 | **-147.2** | Extrap |  |
| 70 | +3 | **Claude Fable 5.1** | low | $3.95 | 27.7x | $0.1424 | 1194 | 1356.2 | **-162.2** | Extrap |  |
| 71 | +1 | **Claude Fable 5.1** | max | $10.92 | 27.7x | $0.3938 | 1272 | 1436.7 | **-164.7** | Obs |  |
| 72 | -8 | **GPT-6.2 Astra** | max | $4.88 | 18.8x | $0.2599 | 1236 | 1402.9 | **-166.9** | Obs |  |
| 73 | -5 | **GPT-6 Astra** | max | $9.21 | 18.8x | $0.4904 | 1282 | 1455.0 | **-173.0** | Obs |  |
| 74 | 0 | **Claude Opus 5** | max | $9.68 | 54.1x | $0.1790 | 1179 | 1373.6 | **-194.6** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python run_all.py                # Rebuilds API workbook, Subscription workbook, all charts & docs/index.html
```
