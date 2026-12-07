# Subscription-Adjusted Tokenomics: Per-Model Value Under Claude, Gemini & ChatGPT Subscriptions

A companion analysis to the [API-cost study](README.md) evaluating all **74 individual Anthropic, Google, and OpenAI model/effort configurations** under **empirically measured per-model subscription subsidization** rather than raw API list prices.

Because AI labs do **not** subsidize all of their own models equally—e.g. Anthropic subsidizes `Claude Opus 5.5` roughly **2× deeper** than `Claude Fable 5.2`, Google burns quota **3× faster** on `Gemini 4 Carbon` than `Gemini 4 Neon`, and OpenAI burns quota **~1.5× faster** on `GPT-6 / 6.2 Astra` than `GPT-6.1 / 6.2 Sol`—the intelligence-per-dollar ranking shifts dramatically once you move from API billing to flat-rate subscriptions.

![Subscription-Adjusted Arena Score vs. Cost](outputs/subscription_score_vs_cost_ranking.png)

## Summary

Normalizing each provider to the comparable **`$100/month` power-user tier** (`Claude Max $100`, `ChatGPT Pro 100 $100`, `Google AI Ultra 5x $99.99`, where every flagship model is natively unlocked) and defining each model's **Effective Subscription Cost** as:

$$\text{Sub-Adjusted Arena Cost} = \frac{\text{API Arena Cost}}{\text{Model Subsidy Multiplier}}$$

a **Semi-Log Expected Curve** fits all 74 individual configurations with **$R^2 = 0.7171$** (up from $0.620$ on raw API pricing, $\text{RMSE} = 48.9$ Elo):

$$\widehat{\text{Arena Score}} = 1359.7 + 44.84 \times \ln(\text{Sub-Adjusted Cost})$$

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

> **Tier Sensitivity Note:** On **Google AI Ultra 20x (`$199.99/mo`)**, Google gives 4× the quota of Ultra 5x for 2× the price—doubling Google's subsidy to **52.0×** for `Neon`/`Hydrogen` (matching Anthropic's Opus pool) and **17.3×** for `Carbon`. On **Claude Pro (`$20/mo`)**, Wokey measured `$164/wk` (`35.5×` subsidy on Opus/Sonnet/Haiku, with Fable pay-as-you-go).

---

## Key Takeaways & Biggest Shifts vs. API Pricing

1. **`Gemini 4 Carbon` Collapses 31–32 Spots:**
   - On raw API pricing, `Gemini 4 Carbon (high)` (`#10`, `+64.3` Elo) and `medium` (`#12`, `+61.2` Elo) were elite value picks.
   - Under Google's **3× Antigravity quota weight** (`8.7×` subsidy vs. `Neon`'s `26.0×`), `Carbon (high)` drops **31 spots to `#41` (`-4.6` Elo)** and `Carbon (medium)` drops **32 spots to `#44` (`-9.6` Elo)**. Meanwhile, `Gemini 4 Neon (xhigh)` (`1314` Elo, `$0.110` sub-cost) is **3× cheaper AND 9 Elo higher** than `Carbon (high)` (`1305` Elo, `$0.328` sub-cost).
2. **`Claude Opus 5.5` & `Sonnet 5.5` Skyrocket Into the Top Tier:**
   - Because Anthropic subsidizes its standard pool (`54.1×`) at roughly **2× the rate of Fable (`27.7×`)** and **2× the rate of OpenAI/Google (`26–28×`)**:
     - `Claude Opus 5.5 (max)` surges **+19 spots** (`#26 → #7`, `+71.1` Elo, `$0.158` sub-cost).
     - `Claude Opus 5.5 (xhigh)` climbs to **`#6` (`+89.9` Elo, `$0.083` sub-cost)** — right on the heels of `Fable 5.2 (low)` (`$0.084`).
     - `Claude Opus 5.5 (medium)` jumps **+16 spots** (`#28 → #12`, `+43.5`), `Claude Sonnet 5.5 (max)` jumps **+24 spots** (`#39 → #15`, `+32.2`), and `Claude Sonnet 5.5 (xhigh)` jumps **+20 spots** (`#33 → #13`, `+36.2`).
3. **`Claude Fable 5.2` Still Sweeps `#1–#5` Despite Half the Subsidy:**
   - Even with `27.7×` marginal subsidization (half of Opus's `54.1×`), `Claude Fable 5.2` holds the top 5 spots (`high` `+117.8`, `medium` `+108.0`, `low` `+101.6`, `xhigh` `+96.8`, `max` `+95.0`) because its raw Elo advantage (`1350–1435`) is so large—though its **50% weekly cap** means heavy users still pair it with `Opus 5.5` for the other half of their weekly quota.
4. **Anthropic Overtakes Google as #1 Provider Under Subscriptions:**
   - **Anthropic:** Mean `+17.7` Elo (up from `+9.4` on API; median `+13.9`).
   - **Google:** Mean `-0.3` Elo (down from `+35.2` on API, pulled down by Carbon's `8.7×` quota weight; `Neon` remains strong at `#8`, `#9`, `#11`).
   - **OpenAI:** Mean `-13.8` Elo (down from `+8.3` on API, as `GPT-6.2 Astra` and `GPT-6 Astra` drop 9–10 spots each under their `18.8×` burn rate, while `GPT-6.1 Sol` and `Terra` remain solid mid-pack value at `#18–#20`).

---

## Provider Summary (API vs. Subscription-Adjusted)

| Provider | Configs | API Mean SAE (Elo) | Sub Mean SAE (Elo) | Sub Median SAE (Elo) | Sub Max SAE (Elo) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Anthropic** | 26 | +9.4 | **+17.7** | +13.9 | +117.8 |
| **Google** | 15 | +35.2 | **-0.3** | +3.0 | +64.6 |
| **OpenAI** | 33 | +8.3 | **-13.8** | -5.0 | +28.1 |

---

## Full Subscription-Adjusted Ranking (All 74 Configurations)

`Δ Rank` is the rank change moving from the 3-provider API ranking to the subscription-adjusted ranking (`+` = improved under subscription pricing). Complete workbook (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Subsidy Multipliers`): [`outputs/subscription_model_ranking.xlsx`](outputs/subscription_model_ranking.xlsx).

<details open>
<summary>All 74 configurations ranked by Subscription Score Above Expected</summary>

| Sub Rank | Δ Rank | Model | Effort | API Cost | Subsidy | Sub Cost | Arena Score | Expected | Sub SAE | Source | Pareto |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | +2 | **Claude Fable 5.2** | high | $6.44 | 27.7x | $0.2322 | 1412 | 1294.2 | **+117.8** | Extrap | Yes |
| 2 | -1 | **Claude Fable 5.2** | medium | $2.81 | 27.7x | $0.1013 | 1365 | 1257.0 | **+108.0** | Extrap | Yes |
| 3 | -1 | **Claude Fable 5.2** | low | $2.32 | 27.7x | $0.0837 | 1350 | 1248.4 | **+101.6** | Extrap | Yes |
| 4 | +2 | **Claude Fable 5.2** | xhigh | $10.28 | 27.7x | $0.3707 | 1412 | 1315.2 | **+96.8** | Extrap |  |
| 5 | +3 | **Claude Fable 5.2** | max | $17.89 | 27.7x | $0.6451 | 1435 | 1340.0 | **+95.0** | Obs | Yes |
| 6 | +3 | **Claude Opus 5.5** | xhigh | $4.49 | 54.1x | $0.0830 | 1338 | 1248.1 | **+89.9** | Interp | Yes |
| 7 | +19 | **Claude Opus 5.5** | max | $8.54 | 54.1x | $0.1579 | 1348 | 1276.9 | **+71.1** | Obs |  |
| 8 | -3 | **Gemini 4 Neon** | high | $1.70 | 26.0x | $0.0654 | 1302 | 1237.4 | **+64.6** | Extrap | Yes |
| 9 | -5 | **Gemini 4 Neon** | medium | $0.89 | 26.0x | $0.0342 | 1272 | 1208.3 | **+63.7** | Extrap | Yes |
| 10 | +7 | **Claude Opus 5.5** | high | $2.21 | 54.1x | $0.0409 | 1276 | 1216.3 | **+59.7** | Obs | Yes |
| 11 | -4 | **Gemini 4 Neon** | xhigh | $2.85 | 26.0x | $0.1096 | 1314 | 1260.5 | **+53.5** | Obs |  |
| 12 | +16 | **Claude Opus 5.5** | medium | $1.59 | 54.1x | $0.0294 | 1245 | 1201.5 | **+43.5** | Extrap | Yes |
| 13 | +20 | **Claude Sonnet 5.5** | xhigh | $2.00 | 54.1x | $0.0370 | 1248 | 1211.8 | **+36.2** | Interp |  |
| 14 | -3 | **Gemini 4 Hydrogen** | high | $0.91 | 26.0x | $0.0350 | 1244 | 1209.3 | **+34.7** | Extrap |  |
| 15 | +24 | **Claude Sonnet 5.5** | max | $4.56 | 54.1x | $0.0843 | 1281 | 1248.8 | **+32.2** | Obs |  |
| 16 | -3 | **Gemini 4 Neon** | low | $0.43 | 26.0x | $0.0165 | 1206 | 1175.7 | **+30.3** | Extrap | Yes |
| 17 | -3 | **Gemini 4 Hydrogen** | xhigh | $1.50 | 26.0x | $0.0577 | 1262 | 1231.8 | **+30.2** | Obs |  |
| 18 | -3 | **GPT-6.1 Sol** | medium | $0.50 | 28.2x | $0.0177 | 1207 | 1178.9 | **+28.1** | Obs | Yes |
| 19 | -3 | **GPT-6.1 Terra** | high | $0.31 | 28.2x | $0.0110 | 1183 | 1157.5 | **+25.5** | Interp | Yes |
| 20 | -2 | **GPT-6.1 Sol** | high | $0.76 | 28.2x | $0.0270 | 1221 | 1197.7 | **+23.3** | Interp | Yes |
| 21 | -2 | **GPT-6.1 Sol** | xhigh | $0.94 | 28.2x | $0.0334 | 1228 | 1207.2 | **+20.8** | Interp |  |
| 22 | -2 | **GPT-6.1 Terra** | xhigh | $0.47 | 28.2x | $0.0167 | 1196 | 1176.1 | **+19.9** | Interp |  |
| 23 | +14 | **Claude Haiku 5.5** | xhigh | $0.27 | 54.1x | $0.0050 | 1141 | 1122.0 | **+19.0** | Extrap | Yes |
| 24 | -2 | **GPT-6.1 Terra** | max | $1.14 | 28.2x | $0.0405 | 1232 | 1215.9 | **+16.1** | Obs |  |
| 25 | +13 | **Claude Sonnet 5.5** | high | $0.86 | 54.1x | $0.0159 | 1190 | 1174.0 | **+16.0** | Obs | Yes |
| 26 | +1 | **GPT-6.1 Terra** | medium | $0.20 | 28.2x | $0.0071 | 1153 | 1137.8 | **+15.2** | Obs | Yes |
| 27 | -6 | **GPT-6.2 Sol** | high | $0.63 | 28.2x | $0.0224 | 1204 | 1189.3 | **+14.7** | Extrap |  |
| 28 | -5 | **GPT-6.2 Sol** | xhigh | $0.72 | 28.2x | $0.0256 | 1209 | 1195.2 | **+13.8** | Extrap | Yes |
| 29 | -4 | **GPT-6.2 Sol** | medium | $0.47 | 28.2x | $0.0167 | 1189 | 1176.1 | **+12.9** | Extrap |  |
| 30 | +21 | **GPT-6 Luna** | low | $0.01 | 28.2x | $0.0004 | 1016 | 1003.5 | **+12.5** | Obs | Yes |
| 31 | +29 | **Claude Haiku 5.5** | low | $0.02 | 54.1x | $0.0004 | 1017 | 1005.3 | **+11.7** | Extrap | Yes |
| 32 | -3 | **GPT-6.1 Sol** | max | $1.45 | 28.2x | $0.0515 | 1238 | 1226.6 | **+11.4** | Obs |  |
| 33 | -9 | **Gemini 4 Hydrogen** | medium | $0.41 | 26.0x | $0.0158 | 1184 | 1173.6 | **+10.4** | Extrap | Yes |
| 34 | -3 | **GPT-6.1 Sol** | low | $0.23 | 28.2x | $0.0082 | 1153 | 1144.1 | **+8.9** | Extrap |  |
| 35 | +6 | **Claude Haiku 5.5** | max | $0.48 | 54.1x | $0.0089 | 1156 | 1147.8 | **+8.2** | Extrap | Yes |
| 36 | -1 | **GPT-6.1 Terra** | low | $0.09 | 28.2x | $0.0032 | 1109 | 1102.0 | **+7.0** | Extrap | Yes |
| 37 | +10 | **Claude Haiku 5.5** | high | $0.16 | 54.1x | $0.0030 | 1102 | 1098.6 | **+3.4** | Obs | Yes |
| 38 | -6 | **Gemini 4 Argon** | high | $1.41 | 26.0x | $0.0542 | 1232 | 1229.0 | **+3.0** | Obs |  |
| 39 | +18 | **Claude Haiku 5.5** | medium | $0.07 | 54.1x | $0.0013 | 1063 | 1061.5 | **+1.5** | Extrap | Yes |
| 40 | -6 | **GPT-6.2 Sol** | max | $1.10 | 28.2x | $0.0390 | 1214 | 1214.2 | **-0.2** | Obs |  |
| 41 | -31 | **Gemini 4 Carbon** | high | $2.84 | 8.7x | $0.3276 | 1305 | 1309.6 | **-4.6** | Obs |  |
| 42 | +1 | **GPT-6 Luna** | medium | $0.04 | 28.2x | $0.0014 | 1061 | 1065.6 | **-4.6** | Obs |  |
| 43 | -7 | **GPT-6.2 Sol** | low | $0.21 | 28.2x | $0.0075 | 1135 | 1140.0 | **-5.0** | Extrap |  |
| 44 | -32 | **Gemini 4 Carbon** | medium | $2.43 | 8.7x | $0.2803 | 1293 | 1302.6 | **-9.6** | Extrap |  |
| 45 | -1 | **GPT-6 Luna** | high | $0.06 | 28.2x | $0.0021 | 1073 | 1083.8 | **-10.8** | Interp | Yes |
| 46 | -6 | **GPT-6 Luna** | max | $0.11 | 28.2x | $0.0039 | 1100 | 1111.0 | **-11.0** | Obs |  |
| 47 | -1 | **GPT-6 Luna** | xhigh | $0.08 | 28.2x | $0.0028 | 1080 | 1096.7 | **-16.7** | Interp | Yes |
| 48 | +10 | **Claude Opus 5.5** | low | $0.66 | 54.1x | $0.0122 | 1144 | 1162.1 | **-18.1** | Extrap |  |
| 49 | -7 | **Gemini 4 Argon** | medium | $1.71 | 26.0x | $0.0658 | 1214 | 1237.6 | **-23.6** | Extrap |  |
| 50 | -5 | **GPT-6 Astra** | high | $4.93 | 18.8x | $0.2625 | 1272 | 1299.7 | **-27.7** | Extrap |  |
| 51 | +10 | **Claude Sonnet 5.5** | medium | $0.42 | 54.1x | $0.0078 | 1112 | 1141.8 | **-29.8** | Extrap |  |
| 52 | +11 | **Claude Fable 5.1** | xhigh | $9.20 | 27.7x | $0.3318 | 1280 | 1310.2 | **-30.2** | Extrap |  |
| 53 | -4 | **GPT-6 Astra** | xhigh | $5.54 | 18.8x | $0.2950 | 1272 | 1304.9 | **-32.9** | Extrap |  |
| 54 | -6 | **GPT-6 Astra** | medium | $4.19 | 18.8x | $0.2231 | 1257 | 1292.4 | **-35.4** | Extrap |  |
| 55 | -1 | **GPT-6.1 Terra** | non-reasoning | $0.27 | 28.2x | $0.0096 | 1114 | 1151.3 | **-37.3** | Extrap |  |
| 56 | -26 | **Gemini 4 Carbon** | low | $2.64 | 8.7x | $0.3045 | 1269 | 1306.3 | **-37.3** | Extrap |  |
| 57 | +7 | **Claude Fable 5.1** | high | $6.51 | 27.7x | $0.2348 | 1256 | 1294.7 | **-38.7** | Extrap |  |
| 58 | -3 | **Gemini 4 Hydrogen** | low | $0.19 | 26.0x | $0.0073 | 1100 | 1139.1 | **-39.1** | Extrap |  |
| 59 | -7 | **GPT-6.2 Astra** | xhigh | $3.14 | 18.8x | $0.1672 | 1236 | 1279.5 | **-43.5** | Extrap |  |
| 60 | -10 | **GPT-6.2 Astra** | high | $2.61 | 18.8x | $0.1390 | 1226 | 1271.2 | **-45.2** | Extrap |  |
| 61 | +1 | **GPT-6 Astra** | max | $9.21 | 18.8x | $0.4904 | 1282 | 1327.7 | **-45.7** | Obs |  |
| 62 | +7 | **Claude Fable 5.1** | max | $10.92 | 27.7x | $0.3938 | 1272 | 1317.9 | **-45.9** | Obs |  |
| 63 | -10 | **GPT-6.2 Astra** | medium | $2.06 | 18.8x | $0.1097 | 1211 | 1260.6 | **-49.6** | Extrap |  |
| 64 | +4 | **Claude Sonnet 5.5** | low | $0.28 | 54.1x | $0.0052 | 1074 | 1123.6 | **-49.6** | Extrap |  |
| 65 | -9 | **GPT-6 Astra** | low | $2.25 | 18.8x | $0.1198 | 1213 | 1264.5 | **-51.5** | Extrap |  |
| 66 | 0 | **Claude Fable 5.1** | medium | $4.87 | 27.7x | $0.1756 | 1225 | 1281.7 | **-56.7** | Extrap |  |
| 67 | -2 | **GPT-6.2 Astra** | max | $4.88 | 18.8x | $0.2599 | 1236 | 1299.2 | **-63.2** | Obs |  |
| 68 | -9 | **GPT-6.2 Astra** | low | $0.88 | 18.8x | $0.0469 | 1157 | 1222.4 | **-65.4** | Extrap |  |
| 69 | -2 | **GPT-6 Sol** | max | $2.14 | 28.2x | $0.0760 | 1176 | 1244.1 | **-68.1** | Obs |  |
| 70 | +2 | **GPT-6 Luna** | non-reasoning | $0.06 | 28.2x | $0.0021 | 1011 | 1083.8 | **-72.8** | Extrap |  |
| 71 | +2 | **Claude Fable 5.1** | low | $3.95 | 27.7x | $0.1424 | 1194 | 1272.3 | **-78.3** | Extrap |  |
| 72 | -2 | **Gemini 3.8 Flash** | medium | $0.81 | 26.0x | $0.0312 | 1114 | 1204.1 | **-90.1** | Extrap |  |
| 73 | -2 | **Gemini 3.8 Flash** | high | $0.93 | 26.0x | $0.0358 | 1120 | 1210.3 | **-90.3** | Obs |  |
| 74 | 0 | **Claude Opus 5** | max | $9.68 | 54.1x | $0.1790 | 1179 | 1282.5 | **-103.5** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python analyze.py                # Generates outputs/arena_score_vs_cost_ranking.xlsx
python analyze_subscriptions.py  # Applies per-model subsidies & generates Excel workbook + chart
```
