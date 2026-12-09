# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **94 model/effort configurations** (31 unique models: 37 observed on Arena + 57 imputed from Artificial Analysis benchmarks).

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — hover points, toggle Observed-only / ±1 SE error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, Gemini, and Meta Muse in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Pareto-Frontier Curve & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

To avoid letting legacy or overpriced laggards distort the benchmark curve, candidate diminishing-returns curves are fitted exclusively to the **15-configuration Pareto frontier** (non-dominated models where no cheaper model scores higher) and selected by small-sample corrected **$\text{AIC}_c$** across strictly increasing, strictly concave families (`Semi-Log`, `Generalized Box-Cox Power Law`, and `Shifted Log`). On the full API frontier, **Shifted Log** wins on $\text{AIC}_c$ ($R^2 = 0.9474$, $\text{RMSE} = 26.3$ Elo), capturing the `~$0.06` fixed baseline inference-cost floor while converging to logarithmic scaling at higher spend:

$$\widehat{\text{Frontier Arena Score}} = 1268.7 + 78.6 \times \ln(\text{Arena Cost} + 0.062)$$

Each model's **Score Above Expected** ($\text{Arena Score} - \widehat{\text{Frontier Arena Score}}$) measures its Elo position relative to the best-in-class frontier: positive values push the frontier outward, while negative values measure the exact Elo gap behind the frontier at that price.

### Key Patterns & Takeaways

- **Only 7 Configurations Sit Above the Smooth Frontier Curve:** `Muse Ember 1.1 (max)` (`+43.6` at `$0.03`), `Claude Fable 5.2 (medium)` (`+36.2` at `$2.06`), `Claude Fable 5.2 (low)` (`+35.4` at `$1.71`), `Muse Ember (max)` (`+25.6` at `$0.02`), `Claude Fable 5.2 (high)` (`+20.2` at `$4.55`), `Muse Ember (xhigh)` (`+13.6` at `$0.02`), and `Gemini 4 Neon (medium)` (`+7.2` at `$0.89`).
- **Mid-Effort Sweet Spots Beat `max` Almost Everywhere:** Pushing from `medium`/`high` to `max` multiplies cost faster than it adds Elo. `Claude Fable 5.2 (medium)` (`+36.2`) and `low` (`+35.4`) outpace `high` (`+20.2`), `xhigh` (`-14.4`), and `max` (`-32.8` vs. the frontier curve, despite holding the highest raw score of `1432`); similarly, `Gemini 4 Neon (medium)` (`+7.2`) beats `high` (`-7.5`) and `xhigh` (`-33.2`).
- **Observed-Only Leaders:** Filtering strictly to observed rows, the closest-to-frontier models are `Muse Ember 1.1 (max)` (`+43.6`), `Muse Ember (max)` (`+25.6`), `GPT-6.1 Terra (medium)` (`-9.4`), `GPT-6.1 Sol (medium)` (`-14.6`), and `MiniMax-M4` (`-16.1`).
- **Provider Distance to Frontier (Mean Elo vs. Frontier):** **Google** sits closest on average (`-50.3`, median `-33.2`), followed by **OpenAI** (`-64.2`, median `-46.6`), **Other** (`-68.1`, median `-67.2`), **DeepSeek** (`-77.5`), **Muse** (`-79.5`, spanning `Muse Ember 1.1` at `+43.6` to `Muse Wonder` at `-219.7`), and **Anthropic** (`-83.1`, wide spread from `Fable 5.2` at `+36.2` to legacy `Opus 5` at `-243.9`). Furthest behind the frontier sit **GLM** (`-177.0`) and **xAI** (`-233.1`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 94 model/effort configurations (37 observed on Arena, 57 with Artificial Analysis `AA Score` and `AA Cost` only).

- **Arena Score Imputation (Precision-Weighted Empirical Bayes):** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using **inverse-variance precision-weighted Empirical Bayes** slopes pooling each major provider's Linear Mixed Model (LMM) slope with the pure within-model fixed-effects slope (`5.983 ± 0.815` Elo/AA) — guarding against between-model confounding while capturing provider scaling differences (`Anthropic: 7.531` [`w=53.4%`], `Google: 6.098` [`w=36.5%`], `OpenAI: 5.087` [`w=72.6%`], `Other: 5.983` [pure within-model FE across heterogeneous labs]). Validated via leave-one-out CV on all 11 multi-anchor observed rows (`RMSE = 17.4` Elo, `MAE = 14.6` Elo — outperforming both pure FE at `23.8` and unshrunk LMM at `20.2`).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\beta_{\text{cost}} = 0.9094 \pm 0.0630$) estimated by **iterated inverse-variance Weighted Least Squares (WLS)** across all $n = 36$ uncensored observed rows (excluding only left-censored `$0.01` display-floor rows). Each row is weighted by $1 / (\hat{\sigma}_{\text{model}}^2 + \sigma_{\text{round},i}^2)$, where $\sigma_{\text{round},i} = (\$0.005 / \sqrt{3}) / \text{Arena Cost}_i$ propagates 2-decimal dollar rounding into log-cost variance.

### 2. Pareto-Frontier Model Selection Diagnostics ($n = 15$ Frontier Configs)

Every frontier curve in both Python ([`frontier.py`](frontier.py)) and the interactive dashboard ([`docs/index.html`](docs/index.html)) is selected by minimizing Gaussian small-sample **$\text{AIC}_c$** ($k = k_{\text{reg}} + 1$ including $\sigma^2$, Burnham & Anderson 2002) across strictly increasing ($f'(C) > 0$), strictly concave ($f''(C) < 0$) diminishing-returns families fitted via exact 1D-profiled global OLS. Unconstrained polynomials are included below for diagnostics only because they violate monotonicity.

| Candidate Model | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Shifted Log ($1268.7 + 78.6\ln(C + 0.062)$)** | **3** | **Yes** | **0.9474** | **0.9387** | **26.28** | **22.40** | **110.1** | **40.29** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9454 | 0.9363 | 26.79 | 24.19 | 110.6 | 41.61 |
| Box-Cox Power Law ($758.2 + 513.8 \cdot C^{0.128}$) | 3 | Yes | 0.9442 | 0.9349 | 27.09 | 24.62 | 111.0 | 46.81 |
| Semi-Log ($1281.5 + 57.4\ln C$) | 2 | Yes | 0.9230 | 0.9171 | 31.81 | 28.19 | 112.0 | 36.64 |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.5041 | 0.4659 | 80.74 | 64.91 | 139.9 | — |

- **Why Shifted Log Wins Here:** Among monotone concave curves, Shifted Log achieves the lowest $\text{AIC}_c$ (`110.1`), highest $R^2$ (`0.9474`), lowest RMSE (`26.28` Elo), lowest MAE (`22.40` Elo), lower LOO-CV RMSE than Power Law (`40.29` vs. `46.81`), and stays strictly concave and finite down to $C = 0$ via its `$0.062` fixed cost floor.

### 3. Observed-Only Sensitivity, Uncertainty & Prompt-Caching Lens
- **Observed-Only Validation:** Running the identical $\text{AIC}_c$ selector exclusively on the **37 observed rows** (13 observed-frontier configs) selects Power Law (`857.5 + 386.8·C^0.146`, $R^2 = 0.9670$, $\text{RMSE} = 19.8$ Elo, $\text{AIC}_c = 90.6$) and yields a **Spearman rank correlation of $\rho = 0.9360$** with the full 94-row frontier residuals (full table in the `Observed Sensitivity` sheet of [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Imputation Uncertainty (`Score_SE`):** Within-model fixed-effects residual SD is `16.51` Elo, propagated with provider-specific Empirical Bayes slope SEs. Every imputed row carries `Score_SE` in the workbook and optional ±1 SE error bars in the [interactive dashboard](https://masonpetrosky.github.io/tokenomics/).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits. Applying published cache-read discounts (95% on Anthropic/Google/OpenAI, 90% on others) cuts effective API spend by ~45% (`Cached Cost (90% Hit)` column in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Pareto Frontier (15 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher Arena Score (ordered by cost):

| Overall Rank | Model | Effort | Arena Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| 39 | **GPT-6 Luna** | low | $0.01 | 1014 | 1062.3 | **-48.3** | Obs |
| 4 | **Muse Ember** | max | $0.02 | 1098 | 1072.4 | **+25.6** | Obs |
| 1 | **Muse Ember 1.1** | max | $0.03 | 1125 | 1081.4 | **+43.6** | Obs |
| 10 | **GPT-6.1 Terra** | medium | $0.19 | 1151 | 1160.4 | **-9.4** | Obs |
| 8 | **GPT-6.1 Terra** | high | $0.28 | 1182 | 1184.4 | **-2.4** | Interp |
| 16 | **GPT-6.1 Terra** | xhigh | $0.43 | 1194 | 1213.0 | **-19.0** | Interp |
| 11 | **Gemini 4 Neon** | low | $0.44 | 1205 | 1214.5 | **-9.5** | Extrap |
| 19 | **GPT-6.1 Sol** | high | $0.65 | 1219 | 1242.0 | **-23.0** | Interp |
| 15 | **MiniMax-M4** | none given | $0.66 | 1227 | 1243.1 | **-16.1** | Obs |
| 7 | **Gemini 4 Neon** | medium | $0.89 | 1272 | 1264.8 | **+7.2** | Extrap |
| 9 | **Gemini 4 Neon** | high | $1.64 | 1303 | 1310.5 | **-7.5** | Extrap |
| 3 | **Claude Fable 5.2** | low | $1.71 | 1349 | 1313.6 | **+35.4** | Extrap |
| 2 | **Claude Fable 5.2** | medium | $2.06 | 1364 | 1327.8 | **+36.2** | Extrap |
| 5 | **Claude Fable 5.2** | high | $4.55 | 1409 | 1388.8 | **+20.2** | Extrap |
| 28 | **Claude Fable 5.2** | max | $12.06 | 1432 | 1464.8 | **-32.8** | Obs |

---

## Full Ranking Relative to Frontier (All 94 Configurations)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details>
<summary>Expand full 94-row ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | **Muse Ember 1.1** | max | $0.03 | 1125 | 1081.4 | **+43.6** | Obs | Yes |
| 2 | **Claude Fable 5.2** | medium | $2.06 | 1364 | 1327.8 | **+36.2** | Extrap | Yes |
| 3 | **Claude Fable 5.2** | low | $1.71 | 1349 | 1313.6 | **+35.4** | Extrap | Yes |
| 4 | **Muse Ember** | max | $0.02 | 1098 | 1072.4 | **+25.6** | Obs | Yes |
| 5 | **Claude Fable 5.2** | high | $4.55 | 1409 | 1388.8 | **+20.2** | Extrap | Yes |
| 6 | **Muse Ember** | xhigh | $0.02 | 1086 | 1072.4 | **+13.6** | Extrap |  |
| 7 | **Gemini 4 Neon** | medium | $0.89 | 1272 | 1264.8 | **+7.2** | Extrap | Yes |
| 8 | **GPT-6.1 Terra** | high | $0.28 | 1182 | 1184.4 | **-2.4** | Interp | Yes |
| 9 | **Gemini 4 Neon** | high | $1.64 | 1303 | 1310.5 | **-7.5** | Extrap | Yes |
| 10 | **GPT-6.1 Terra** | medium | $0.19 | 1151 | 1160.4 | **-9.4** | Obs | Yes |
| 11 | **Gemini 4 Neon** | low | $0.44 | 1205 | 1214.5 | **-9.5** | Extrap | Yes |
| 12 | **GPT-6.1 Terra** | low | $0.08 | 1105 | 1115.4 | **-10.4** | Extrap |  |
| 13 | **Claude Fable 5.2** | xhigh | $7.10 | 1409 | 1423.4 | **-14.4** | Extrap |  |
| 14 | **GPT-6.1 Sol** | medium | $0.46 | 1203 | 1217.6 | **-14.6** | Obs |  |
| 15 | **MiniMax-M4** | none given | $0.66 | 1227 | 1243.1 | **-16.1** | Obs | Yes |
| 16 | **GPT-6.1 Terra** | xhigh | $0.43 | 1194 | 1213.0 | **-19.0** | Interp | Yes |
| 17 | **GPT-6 Luna** | medium | $0.03 | 1060 | 1081.4 | **-21.4** | Obs |  |
| 18 | **GPT-6.1 Sol** | low | $0.22 | 1147 | 1169.3 | **-22.3** | Extrap |  |
| 19 | **GPT-6.1 Sol** | high | $0.65 | 1219 | 1242.0 | **-23.0** | Interp | Yes |
| 20 | **GPT-6 Luna** | high | $0.05 | 1072 | 1096.8 | **-24.8** | Interp |  |
| 21 | **Gemini 4 Hydrogen** | high | $0.97 | 1246 | 1271.2 | **-25.2** | Extrap |  |
| 22 | **Gemini 4 Carbon** | high | $2.26 | 1307 | 1334.9 | **-27.9** | Obs |  |
| 23 | **GPT-6.1 Sol** | xhigh | $0.77 | 1226 | 1254.2 | **-28.2** | Interp |  |
| 24 | **Gemini 4 Carbon** | medium | $1.95 | 1295 | 1323.6 | **-28.6** | Extrap |  |
| 25 | **GPT-6 Luna** | xhigh | $0.07 | 1080 | 1109.7 | **-29.7** | Interp |  |
| 26 | **GPT-6 Luna** | max | $0.11 | 1100 | 1130.5 | **-30.5** | Obs |  |
| 27 | **Gemini 4 Hydrogen** | medium | $0.45 | 1185 | 1216.1 | **-31.1** | Extrap |  |
| 28 | **Claude Fable 5.2** | max | $12.06 | 1432 | 1464.8 | **-32.8** | Obs | Yes |
| 29 | **Gemini 4 Neon** | xhigh | $2.69 | 1315 | 1348.2 | **-33.2** | Obs |  |
| 30 | **Claude Opus 5.5** | xhigh | $4.56 | 1348 | 1389.0 | **-41.0** | Interp |  |
| 31 | **Claude Haiku 5.5** | xhigh | $0.27 | 1141 | 1182.1 | **-41.1** | Extrap |  |
| 32 | **GPT-6.1 Terra** | max | $0.99 | 1231 | 1272.7 | **-41.7** | Obs |  |
| 33 | **GPT-6.2 Sol** | medium | $0.52 | 1184 | 1226.2 | **-42.2** | Extrap |  |
| 34 | **GPT-6.1 Sol** | max | $1.10 | 1238 | 1280.5 | **-42.5** | Obs |  |
| 35 | **Gemini 4 Hydrogen** | xhigh | $1.56 | 1264 | 1306.7 | **-42.7** | Obs |  |
| 36 | **GPT-6.2 Sol** | high | $0.68 | 1199 | 1245.2 | **-46.2** | Extrap |  |
| 37 | **GPT-6.2 Sol** | low | $0.24 | 1128 | 1174.6 | **-46.6** | Extrap |  |
| 38 | **Claude Haiku 5.5** | high | $0.16 | 1103 | 1150.5 | **-47.5** | Obs |  |
| 39 | **GPT-6 Luna** | low | $0.01 | 1014 | 1062.3 | **-48.3** | Obs | Yes |
| 40 | **Claude Haiku 5.5** | medium | $0.08 | 1065 | 1115.4 | **-50.4** | Extrap |  |
| 41 | **GPT-6.2 Sol** | xhigh | $0.78 | 1204 | 1255.2 | **-51.2** | Extrap |  |
| 42 | **Claude Haiku 5.5** | low | $0.02 | 1020 | 1072.4 | **-52.4** | Extrap |  |
| 43 | **MiMo-V2.6-Pro** | none given | $0.18 | 1102 | 1157.3 | **-55.3** | Obs |  |
| 44 | **DeepSeek V4.1 Flash 1017** | max | $0.18 | 1101 | 1157.3 | **-56.3** | Obs |  |
| 45 | **Gemini 4 Argon** | high | $1.23 | 1231 | 1288.8 | **-57.8** | Obs |  |
| 46 | **Gemini 4 Carbon** | low | $2.11 | 1270 | 1329.6 | **-59.6** | Extrap |  |
| 47 | **DeepSeek V4.1 Flash 1017** | high | $0.14 | 1083 | 1143.1 | **-60.1** | Extrap |  |
| 48 | **Claude Opus 5.5** | high | $2.43 | 1280 | 1340.4 | **-60.4** | Obs |  |
| 49 | **Claude Haiku 5.5** | max | $0.46 | 1156 | 1217.6 | **-61.6** | Extrap |  |
| 50 | **Claude Opus 5.5** | medium | $1.78 | 1250 | 1316.7 | **-66.7** | Extrap |  |
| 51 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 1110 | 1177.2 | **-67.2** | Extrap |  |
| 52 | **Gemini 4 Hydrogen** | low | $0.22 | 1099 | 1169.3 | **-70.3** | Extrap |  |
| 53 | **Claude Opus 5.5** | max | $8.08 | 1359 | 1433.5 | **-74.5** | Obs |  |
| 54 | **GPT-6.2 Sol** | max | $1.17 | 1209 | 1285.1 | **-76.1** | Obs |  |
| 55 | **Inkling 2 Small** | none given | $0.27 | 1103 | 1182.1 | **-79.1** | Obs |  |
| 56 | **Claude Sonnet 5.5** | xhigh | $2.33 | 1252 | 1337.2 | **-85.2** | Interp |  |
| 57 | **GPT-6 Luna** | non-reasoning | $0.05 | 1009 | 1096.8 | **-87.8** | Extrap |  |
| 58 | **Gemini 4 Argon** | medium | $1.48 | 1213 | 1302.7 | **-89.7** | Extrap |  |
| 59 | **Claude Sonnet 5.5** | high | $1.07 | 1185 | 1278.4 | **-93.4** | Obs |  |
| 60 | **Claude Opus 5.5** | low | $0.77 | 1152 | 1254.2 | **-102.2** | Extrap |  |
| 61 | **GPT-6.2 Astra** | low | $0.76 | 1147 | 1253.3 | **-106.3** | Extrap |  |
| 62 | **Claude Sonnet 5.5** | max | $5.00 | 1289 | 1396.1 | **-107.1** | Obs |  |
| 63 | **GPT-6 Astra** | high | $3.82 | 1267 | 1375.3 | **-108.3** | Extrap |  |
| 64 | **GPT-6.2 Astra** | medium | $1.71 | 1203 | 1313.6 | **-110.6** | Extrap |  |
| 65 | **GPT-6 Astra** | medium | $3.27 | 1252 | 1363.3 | **-111.3** | Extrap |  |
| 66 | **GPT-6 Astra** | low | $1.80 | 1206 | 1317.5 | **-111.5** | Extrap |  |
| 67 | **GPT-6.2 Astra** | high | $2.14 | 1218 | 1330.7 | **-112.7** | Extrap |  |
| 68 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.13 | 1023 | 1139.1 | **-116.1** | Extrap |  |
| 69 | **GPT-6.2 Astra** | xhigh | $2.56 | 1228 | 1344.4 | **-116.4** | Extrap |  |
| 70 | **GPT-6 Astra** | xhigh | $4.27 | 1267 | 1383.9 | **-116.9** | Extrap |  |
| 71 | **Claude Sonnet 5.5** | medium | $0.54 | 1110 | 1228.8 | **-118.8** | Extrap |  |
| 72 | **Amazon Ergo** | none given | $0.31 | 1069 | 1191.0 | **-122.0** | Obs |  |
| 73 | **Claude Sonnet 5.5** | low | $0.37 | 1072 | 1202.8 | **-130.8** | Extrap |  |
| 74 | **Muse Spark 1.3** | max | $0.66 | 1112 | 1243.1 | **-131.1** | Obs |  |
| 75 | **Gemini 3.8 Flash** | medium | $0.76 | 1116 | 1253.3 | **-137.3** | Extrap |  |
| 76 | **Gemini 3.8 Flash** | high | $0.87 | 1122 | 1263.2 | **-141.2** | Obs |  |
| 77 | **GPT-6 Astra** | max | $6.93 | 1277 | 1421.5 | **-144.5** | Obs |  |
| 78 | **GPT-6 Sol** | max | $2.03 | 1180 | 1326.7 | **-146.7** | Obs |  |
| 79 | **GPT-6.2 Astra** | max | $3.89 | 1228 | 1376.7 | **-148.7** | Obs |  |
| 80 | **GLM-5.4** | max | $0.99 | 1123 | 1272.7 | **-149.7** | Obs |  |
| 81 | **Claude Fable 5.1** | high | $6.13 | 1258 | 1412.0 | **-154.0** | Extrap |  |
| 82 | **Claude Fable 5.1** | xhigh | $8.54 | 1281 | 1437.8 | **-156.8** | Extrap |  |
| 83 | **Claude Fable 5.1** | medium | $4.65 | 1228 | 1390.5 | **-162.5** | Extrap |  |
| 84 | **Claude Fable 5.1** | low | $3.81 | 1198 | 1375.1 | **-177.1** | Extrap |  |
| 85 | **Claude Fable 5.1** | max | $10.06 | 1273 | 1450.6 | **-177.6** | Obs |  |
| 86 | **GLM-5.3** | low | $0.47 | 1040 | 1219.1 | **-179.1** | Extrap |  |
| 87 | **GLM-5.3** | max | $1.36 | 1094 | 1296.4 | **-202.4** | Obs |  |
| 88 | **Muse Wonder** | high | $1.30 | 1084 | 1293.0 | **-209.0** | Extrap |  |
| 89 | **Grok 4.7** | low | $1.47 | 1091 | 1302.2 | **-211.2** | Extrap |  |
| 90 | **Muse Wonder** | max | $1.90 | 1102 | 1321.7 | **-219.7** | Obs |  |
| 91 | **Grok 4.6** | xhigh | $2.07 | 1101 | 1328.2 | **-227.2** | Obs |  |
| 92 | **Grok 4.7** | high | $2.90 | 1115 | 1354.0 | **-239.0** | Extrap |  |
| 93 | **Claude Opus 5** | max | $7.05 | 1179 | 1422.9 | **-243.9** | Obs |  |
| 94 | **Grok 4.7** | xhigh | $3.57 | 1115 | 1370.1 | **-255.1** | Obs |  |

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
├── frontier.py                                         # Shared monotone-concave AICc frontier selector
├── analyze.py                                          # Precision-weighted EB/WLS imputation, API frontier & sensitivity
├── analyze_subscriptions.py                            # Per-model subscription subsidies & $20/$100/$200 tiers
├── build_dashboard.py                                  # Generates self-contained docs/index.html (exact AICc parity)
├── data/
│   ├── Artificial Analysis vs. Arena Score and Cost.xlsx
│   └── subscription_subsidies.xlsx                     # Measured per-model subsidy multipliers ($20/$100/$200)
├── docs/
│   └── index.html                                      # Live interactive GitHub Pages dashboard
├── outputs/
│   ├── arena_score_vs_cost_ranking.xlsx                # 94-row API workbook (4 sheets)
│   ├── arena_score_vs_cost_ranking.png                 # API-cost two-panel figure
│   ├── subscription_model_ranking.xlsx                 # 80-row subscription workbook (5 sheets)
│   ├── subscription_score_vs_cost_ranking.png          # $100/mo subscription two-panel figure
│   └── subscription_tier_comparison.png                # $20 vs. $100 vs. $200 tier comparison chart
├── requirements.txt
├── LICENSE
├── README.md                                           # API-cost tokenomics report
└── SUBSCRIPTIONS.md                                    # Per-model subscription tokenomics report
```
