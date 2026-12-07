# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **93 model/effort configurations** (30 unique models: 36 observed on Arena + 57 imputed from Artificial Analysis benchmarks).

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — hover points, toggle Observed-only / ±1 SE error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Pareto-Frontier Curve & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

To avoid letting legacy or overpriced laggards distort the benchmark curve, the expected cost-to-intelligence curve is fitted exclusively to the **16-configuration Pareto frontier** (non-dominated models where no cheaper model scores higher) using a **Power-Law Diminishing-Returns Model**, and all 93 configurations are then scored against that frontier:

$$\widehat{\text{Frontier Arena Score}} = 629.1 + 630.3 \times (\text{Arena Cost})^{0.1004}$$

Each model's **Score Above Expected** ($\text{Arena Score} - \widehat{\text{Frontier Arena Score}}$) measures its Elo position relative to the best-in-class frontier: positive values push the frontier outward, while negative values measure the exact Elo gap behind the frontier at that price.

### Key Patterns & Takeaways

- **Only 7 Configurations Sit Above the Smooth Frontier Curve:** `Muse Ember (max)` (`+42.3` at `$0.02`), `Claude Fable 5.2 (medium)` (`+36.7` at `$2.81`), `Claude Fable 5.2 (low)` (`+35.0` at `$2.32`), `Muse Ember (xhigh)` (`+31.3` at `$0.02`), `Claude Fable 5.2 (high)` (`+23.0` at `$6.44`), `Gemini 4 Neon (medium)` (`+19.9` at `$0.89`), and `Gemini 4 Neon (high)` (`+8.1` at `$1.70`).
- **Mid-Effort Sweet Spots Beat `max` Almost Everywhere:** Pushing from `medium`/`high` to `max` multiplies cost faster than it adds Elo. `Claude Fable 5.2 (medium)` (`+36.7`) and `low` (`+35.0`) outpace `high` (`+23.0`) and `max` (`-35.8` vs. the frontier curve, despite holding the highest raw score of `1435`); similarly, `Gemini 4 Neon (medium)` (`+19.9`) beats `high` (`+8.1`) and `xhigh` (`-15.3`).
- **Observed-Only Leaders:** Filtering strictly to observed rows, the closest-to-frontier models are `Muse Ember (max)` (`+42.3`), `GPT-6.1 Sol (medium)` (`-10.0`), `GPT-6 Luna (low)` (`-10.1`), `GPT-6.1 Terra (medium)` (`-12.4`), and `Gemini 4 Neon (xhigh)` (`-15.3`).
- **Provider Distance to Frontier (Mean Elo vs. Frontier):** **Google** sits closest on average (`-40.5`, median `-24.0`), followed by **OpenAI** (`-56.6`, median `-35.8`) and **Anthropic** (`-70.2`, wide spread from `Fable 5.2` at `+36.7` to legacy `Opus 5` at `-241.7`). Furthest behind the frontier sit **GLM** (`-162.9`) and **xAI** (`-203.1`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 93 model/effort configurations (36 observed on Arena, 57 with Artificial Analysis `AA Score` and `AA Cost` only).

- **Arena Score Imputation:** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using provider-group slopes combining within-model fixed effects (`5.598` Elo/AA) and shrunk LMM slopes (`Anthropic: 7.759`, `Google: 5.994`, `OpenAI: 4.927`, `Other: 5.598`).
- **Arena Cost Imputation:** Log-linearly interpolated between flanking same-model anchors when available, and extrapolated otherwise via within-model log-log cost elasticity ($\beta_{\text{cost}} = 0.9521$, estimated on observed anchors $\ge \$0.04$).

### 2. Pareto-Frontier Curve Fit Diagnostics ($n = 16$ Frontier Configs)

| Candidate Model | Params ($k$) | Frontier $R^2$ | Adj. $R^2$ | Frontier RMSE (Elo) | MAE (Elo) | AIC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Power Law ($629.1 + 630.3 \cdot C^{0.100}$)** | **3** | **0.9555** | **0.9487** | **23.84** | **20.63** | **107.5** |
| Shifted Log ($a + b\ln(C + 0.044)$) | 3 | 0.9627 | 0.9569 | 21.85 | 17.65 | 104.7 |
| Log-Quadratic ($\text{poly}_2(\ln C)$) | 3 | 0.9573 | 0.9507 | 23.37 | 20.02 | 106.8 |
| Semi-Log ($a + b\ln C$) | 2 | 0.9385 | 0.9341 | 28.04 | 24.14 | 110.7 |
| Linear ($a + b \cdot C$) | 2 | 0.4827 | 0.4458 | 81.34 | 64.06 | 144.8 |

- **Why Pareto-Frontier Fitting:** Fitting on the 16 non-dominated models eliminates arbitrary outlier cutoffs and makes the benchmark curve completely immune to legacy or overpriced laggards. Power Law ($p = 0.1004$) is strictly increasing and concave on $(0, \infty)$ while capturing the statistically significant curvature ($p = 0.033$) along the frontier.

### 3. Observed-Only Sensitivity, Uncertainty & Prompt-Caching Lens
- **Observed-Only Validation:** Fitting the Power-Law frontier exclusively on the **36 observed rows** (15 observed-frontier configs) yields $R^2 = 0.9675$, $\text{RMSE} = 19.4$ Elo, and a **Spearman rank correlation of $\rho = 0.9511$** with the full 93-row frontier residuals (full table in the `Observed Sensitivity` sheet of [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Imputation Uncertainty (`Score_SE`):** Within-model fixed-effects residual SD is `14.25` Elo (slope SE `0.704`). Every imputed row carries a propagated `Score_SE` in the workbook and optional ±1 SE error bars in the [interactive dashboard](https://masonpetrosky.github.io/tokenomics/).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits. Applying published cache-read discounts (95% on Anthropic/Google/OpenAI, 90% on others) cuts effective API spend by ~45% (`Cached Cost (90% Hit)` column in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Pareto Frontier (16 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher Arena Score (ordered by cost):

| Overall Rank | Model | Effort | Arena Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| 12 | **GPT-6 Luna** | low | $0.01 | 1016 | 1026.1 | **-10.1** | Obs |
| 1 | **Muse Ember** | max | $0.02 | 1097 | 1054.7 | **+42.3** | Obs |
| 15 | **GPT-6.1 Terra** | low | $0.09 | 1109 | 1124.1 | **-15.1** | Extrap |
| 13 | **GPT-6.1 Terra** | medium | $0.20 | 1153 | 1165.4 | **-12.4** | Obs |
| 9 | **GPT-6.1 Terra** | high | $0.31 | 1183 | 1189.5 | **-6.5** | Interp |
| 20 | **Gemini 4 Hydrogen** | medium | $0.41 | 1184 | 1205.5 | **-21.5** | Extrap |
| 8 | **Gemini 4 Neon** | low | $0.43 | 1206 | 1208.2 | **-2.2** | Extrap |
| 11 | **GPT-6.1 Sol** | medium | $0.50 | 1207 | 1217.0 | **-10.0** | Obs |
| 29 | **GPT-6.2 Sol** | xhigh | $0.72 | 1209 | 1239.0 | **-30.0** | Extrap |
| 19 | **GPT-6.1 Sol** | high | $0.76 | 1221 | 1242.3 | **-21.3** | Interp |
| 6 | **Gemini 4 Neon** | medium | $0.89 | 1272 | 1252.1 | **+19.9** | Extrap |
| 7 | **Gemini 4 Neon** | high | $1.70 | 1302 | 1293.9 | **+8.1** | Extrap |
| 3 | **Claude Fable 5.2** | low | $2.32 | 1350 | 1315.0 | **+35.0** | Extrap |
| 2 | **Claude Fable 5.2** | medium | $2.81 | 1365 | 1328.3 | **+36.7** | Extrap |
| 5 | **Claude Fable 5.2** | high | $6.44 | 1412 | 1389.0 | **+23.0** | Extrap |
| 35 | **Claude Fable 5.2** | max | $17.89 | 1435 | 1471.0 | **-36.0** | Obs |

---

## Full Ranking Relative to Frontier (All 93 Configurations)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details>
<summary>Expand full 93-row ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | **Muse Ember** | max | $0.02 | 1097 | 1054.7 | **+42.3** | Obs | Yes |
| 2 | **Claude Fable 5.2** | medium | $2.81 | 1365 | 1328.3 | **+36.7** | Extrap | Yes |
| 3 | **Claude Fable 5.2** | low | $2.32 | 1350 | 1315.0 | **+35.0** | Extrap | Yes |
| 4 | **Muse Ember** | xhigh | $0.02 | 1086 | 1054.7 | **+31.3** | Extrap |  |
| 5 | **Claude Fable 5.2** | high | $6.44 | 1412 | 1389.0 | **+23.0** | Extrap | Yes |
| 6 | **Gemini 4 Neon** | medium | $0.89 | 1272 | 1252.1 | **+19.9** | Extrap | Yes |
| 7 | **Gemini 4 Neon** | high | $1.70 | 1302 | 1293.9 | **+8.1** | Extrap | Yes |
| 8 | **Gemini 4 Neon** | low | $0.43 | 1206 | 1208.2 | **-2.2** | Extrap | Yes |
| 9 | **GPT-6.1 Terra** | high | $0.31 | 1183 | 1189.5 | **-6.5** | Interp | Yes |
| 10 | **Gemini 4 Hydrogen** | high | $0.91 | 1244 | 1253.5 | **-9.5** | Extrap |  |
| 11 | **GPT-6.1 Sol** | medium | $0.50 | 1207 | 1217.0 | **-10.0** | Obs | Yes |
| 12 | **GPT-6 Luna** | low | $0.01 | 1016 | 1026.1 | **-10.1** | Obs | Yes |
| 13 | **GPT-6.1 Terra** | medium | $0.20 | 1153 | 1165.4 | **-12.4** | Obs | Yes |
| 14 | **Claude Fable 5.2** | xhigh | $10.28 | 1412 | 1425.5 | **-13.5** | Extrap |  |
| 15 | **GPT-6.1 Terra** | low | $0.09 | 1109 | 1124.1 | **-15.1** | Extrap | Yes |
| 16 | **Gemini 4 Neon** | xhigh | $2.85 | 1314 | 1329.3 | **-15.3** | Obs |  |
| 17 | **GPT-6.1 Terra** | xhigh | $0.47 | 1196 | 1213.4 | **-17.4** | Interp |  |
| 18 | **GPT-6.1 Sol** | low | $0.23 | 1153 | 1173.0 | **-20.0** | Extrap |  |
| 19 | **GPT-6.1 Sol** | high | $0.76 | 1221 | 1242.3 | **-21.3** | Interp | Yes |
| 20 | **Gemini 4 Hydrogen** | medium | $0.41 | 1184 | 1205.5 | **-21.5** | Extrap | Yes |
| 21 | **Gemini 4 Hydrogen** | xhigh | $1.50 | 1262 | 1285.6 | **-23.6** | Obs |  |
| 22 | **Claude Opus 5.5** | xhigh | $4.49 | 1338 | 1362.0 | **-24.0** | Interp |  |
| 23 | **Gemini 4 Carbon** | high | $2.84 | 1305 | 1329.0 | **-24.0** | Obs |  |
| 24 | **GPT-6 Luna** | medium | $0.04 | 1061 | 1085.4 | **-24.4** | Obs |  |
| 25 | **GPT-6.2 Sol** | medium | $0.47 | 1189 | 1213.4 | **-24.4** | Extrap |  |
| 26 | **Gemini 4 Carbon** | medium | $2.43 | 1293 | 1318.2 | **-25.2** | Extrap |  |
| 27 | **GPT-6.2 Sol** | high | $0.63 | 1204 | 1230.8 | **-26.8** | Extrap |  |
| 28 | **GPT-6.1 Sol** | xhigh | $0.94 | 1228 | 1255.5 | **-27.5** | Interp |  |
| 29 | **GPT-6.2 Sol** | xhigh | $0.72 | 1209 | 1239.0 | **-30.0** | Extrap | Yes |
| 30 | **GPT-6 Luna** | high | $0.06 | 1073 | 1104.3 | **-31.3** | Interp |  |
| 31 | **GPT-6.2 Sol** | low | $0.21 | 1135 | 1168.0 | **-33.0** | Extrap |  |
| 32 | **GPT-6 Luna** | max | $0.11 | 1100 | 1134.1 | **-34.1** | Obs |  |
| 33 | **Claude Opus 5.5** | high | $2.21 | 1276 | 1311.6 | **-35.6** | Obs |  |
| 34 | **GPT-6.1 Terra** | max | $1.14 | 1232 | 1267.8 | **-35.8** | Obs |  |
| 35 | **Claude Fable 5.2** | max | $17.89 | 1435 | 1471.0 | **-36.0** | Obs | Yes |
| 36 | **Claude Haiku 5.5** | low | $0.02 | 1017 | 1054.7 | **-37.7** | Extrap |  |
| 37 | **GPT-6 Luna** | xhigh | $0.08 | 1080 | 1118.3 | **-38.3** | Interp |  |
| 38 | **Claude Haiku 5.5** | xhigh | $0.27 | 1141 | 1181.8 | **-40.8** | Extrap |  |
| 39 | **Claude Opus 5.5** | medium | $1.59 | 1245 | 1289.4 | **-44.4** | Extrap |  |
| 40 | **MiniMax-M4** | none given | $0.72 | 1194 | 1239.0 | **-45.0** | Obs |  |
| 41 | **GPT-6.1 Sol** | max | $1.45 | 1238 | 1283.4 | **-45.4** | Obs |  |
| 42 | **Claude Haiku 5.5** | medium | $0.07 | 1063 | 1111.7 | **-48.7** | Extrap |  |
| 43 | **Gemini 4 Argon** | high | $1.41 | 1232 | 1281.5 | **-49.5** | Obs |  |
| 44 | **GPT-6.2 Sol** | max | $1.10 | 1214 | 1265.5 | **-51.5** | Obs |  |
| 45 | **Claude Haiku 5.5** | high | $0.16 | 1102 | 1153.5 | **-51.5** | Obs |  |
| 46 | **DeepSeek V4.1 Flash 1017** | max | $0.17 | 1102 | 1156.7 | **-54.7** | Obs |  |
| 47 | **Gemini 4 Carbon** | low | $2.64 | 1269 | 1323.9 | **-54.9** | Extrap |  |
| 48 | **Claude Sonnet 5.5** | xhigh | $2.00 | 1248 | 1304.8 | **-56.8** | Interp |  |
| 49 | **DeepSeek V4.1 Flash 1017** | high | $0.13 | 1085 | 1142.7 | **-57.7** | Extrap |  |
| 50 | **Claude Haiku 5.5** | max | $0.48 | 1156 | 1214.6 | **-58.6** | Extrap |  |
| 51 | **Claude Sonnet 5.5** | high | $0.86 | 1190 | 1249.9 | **-59.9** | Obs |  |
| 52 | **MiMo-V2.6-Pro** | none given | $0.19 | 1102 | 1162.6 | **-60.6** | Obs |  |
| 53 | **Gemini 4 Hydrogen** | low | $0.19 | 1100 | 1162.6 | **-62.6** | Extrap |  |
| 54 | **Claude Opus 5.5** | max | $8.54 | 1348 | 1410.8 | **-62.8** | Obs |  |
| 55 | **GPT-6.1 Terra** | non-reasoning | $0.27 | 1114 | 1181.8 | **-67.8** | Extrap |  |
| 56 | **Inkling 2 Small** | none given | $0.27 | 1104 | 1181.8 | **-77.8** | Obs |  |
| 57 | **Gemini 4 Argon** | medium | $1.71 | 1214 | 1294.3 | **-80.3** | Extrap |  |
| 58 | **Claude Sonnet 5.5** | max | $4.56 | 1281 | 1363.1 | **-82.1** | Obs |  |
| 59 | **Claude Opus 5.5** | low | $0.66 | 1144 | 1233.7 | **-89.7** | Extrap |  |
| 60 | **GPT-6 Luna** | non-reasoning | $0.06 | 1011 | 1104.3 | **-93.3** | Extrap |  |
| 61 | **Amazon Ergo** | none given | $0.33 | 1099 | 1193.0 | **-94.0** | Obs |  |
| 62 | **GPT-6.2 Astra** | low | $0.88 | 1157 | 1251.4 | **-94.4** | Extrap |  |
| 63 | **Claude Sonnet 5.5** | medium | $0.42 | 1112 | 1206.8 | **-94.8** | Extrap |  |
| 64 | **GPT-6.2 Astra** | medium | $2.06 | 1211 | 1306.8 | **-95.8** | Extrap |  |
| 65 | **GPT-6 Astra** | high | $4.93 | 1272 | 1368.9 | **-96.9** | Extrap |  |
| 66 | **GPT-6.2 Astra** | high | $2.61 | 1226 | 1323.1 | **-97.1** | Extrap |  |
| 67 | **GPT-6 Astra** | low | $2.25 | 1213 | 1312.9 | **-99.9** | Extrap |  |
| 68 | **GPT-6 Astra** | medium | $4.19 | 1257 | 1356.9 | **-99.9** | Extrap |  |
| 69 | **GPT-6.2 Astra** | xhigh | $3.14 | 1236 | 1336.1 | **-100.1** | Extrap |  |
| 70 | **GPT-6 Astra** | xhigh | $5.54 | 1272 | 1377.6 | **-105.6** | Extrap |  |
| 71 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.12 | 1029 | 1138.6 | **-109.6** | Extrap |  |
| 72 | **Claude Sonnet 5.5** | low | $0.28 | 1074 | 1183.8 | **-109.8** | Extrap |  |
| 73 | **Muse Spark 1.3** | max | $0.58 | 1112 | 1225.9 | **-113.9** | Obs |  |
| 74 | **GLM-5.4** | max | $1.06 | 1131 | 1263.1 | **-132.1** | Obs |  |
| 75 | **GPT-6.2 Astra** | max | $4.88 | 1236 | 1368.1 | **-132.1** | Obs |  |
| 76 | **Gemini 3.8 Flash** | medium | $0.81 | 1114 | 1246.2 | **-132.2** | Extrap |  |
| 77 | **GPT-6 Sol** | max | $2.14 | 1176 | 1309.4 | **-133.4** | Obs |  |
| 78 | **Claude Fable 5.1** | high | $6.51 | 1256 | 1389.8 | **-133.8** | Extrap |  |
| 79 | **GPT-6 Astra** | max | $9.21 | 1282 | 1416.8 | **-134.8** | Obs |  |
| 80 | **Gemini 3.8 Flash** | high | $0.93 | 1120 | 1254.8 | **-134.8** | Obs |  |
| 81 | **Claude Fable 5.1** | xhigh | $9.20 | 1280 | 1416.7 | **-136.7** | Extrap |  |
| 82 | **Claude Fable 5.1** | medium | $4.87 | 1225 | 1368.0 | **-143.0** | Extrap |  |
| 83 | **Claude Fable 5.1** | max | $10.92 | 1272 | 1430.3 | **-158.3** | Obs |  |
| 84 | **Claude Fable 5.1** | low | $3.95 | 1194 | 1352.6 | **-158.6** | Extrap |  |
| 85 | **GLM-5.3** | low | $0.48 | 1046 | 1214.6 | **-168.6** | Extrap |  |
| 86 | **Grok 4.7** | low | $1.28 | 1094 | 1275.2 | **-181.2** | Extrap |  |
| 87 | **Muse Wonder** | high | $1.17 | 1087 | 1269.4 | **-182.4** | Extrap |  |
| 88 | **GLM-5.3** | max | $1.46 | 1096 | 1283.8 | **-187.8** | Obs |  |
| 89 | **Muse Wonder** | max | $1.75 | 1104 | 1295.8 | **-191.8** | Obs |  |
| 90 | **Grok 4.6** | xhigh | $1.89 | 1100 | 1301.0 | **-201.0** | Obs |  |
| 91 | **Grok 4.7** | high | $2.62 | 1116 | 1323.4 | **-207.4** | Extrap |  |
| 92 | **Grok 4.7** | xhigh | $3.26 | 1116 | 1338.8 | **-222.8** | Obs |  |
| 93 | **Claude Opus 5** | max | $9.68 | 1179 | 1420.7 | **-241.7** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API analysis, Subscription analysis, and rebuilds docs/index.html
```

### Repository Structure

```text
.
├── run_all.py                                          # One-command pipeline for all analyses & dashboard
├── analyze.py                                          # API-cost imputation, frontier fit, caching & sensitivity
├── analyze_subscriptions.py                            # Per-model subscription subsidies & $20/$100/$200 tiers
├── build_dashboard.py                                  # Generates self-contained docs/index.html
├── data/
│   ├── Artificial Analysis vs. Arena Score and Cost.xlsx
│   └── subscription_subsidies.xlsx                     # Measured per-model subsidy multipliers ($20/$100/$200)
├── docs/
│   └── index.html                                      # Live interactive GitHub Pages dashboard
├── outputs/
│   ├── arena_score_vs_cost_ranking.xlsx                # 93-row API workbook (4 sheets)
│   ├── arena_score_vs_cost_ranking.png                 # API-cost two-panel figure
│   ├── subscription_model_ranking.xlsx                 # 79-row subscription workbook (5 sheets)
│   ├── subscription_score_vs_cost_ranking.png          # $100/mo subscription two-panel figure
│   └── subscription_tier_comparison.png                # $20 vs. $100 vs. $200 tier comparison chart
├── requirements.txt
├── LICENSE
├── README.md                                           # API-cost tokenomics report
└── SUBSCRIPTIONS.md                                    # Per-model subscription tokenomics report
```
