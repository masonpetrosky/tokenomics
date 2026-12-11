# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **94 model/effort configurations** (31 unique models: 37 observed on Arena + 57 imputed from Artificial Analysis benchmarks).

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — hover points, toggle Observed-only / ±1 SE error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, Gemini, and Meta Muse in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Pareto-Frontier Curve & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

To avoid letting legacy or overpriced laggards distort the benchmark curve, candidate diminishing-returns curves are fitted exclusively to the **15-configuration Pareto frontier** (non-dominated models where no cheaper model scores higher) and selected by small-sample corrected **$\text{AIC}_c$** across strictly increasing, strictly concave families (`Semi-Log`, `Generalized Box-Cox Power Law`, and `Shifted Log`). On the full API frontier, **Shifted Log** wins on $\text{AIC}_c$ ($R^2 = 0.9368$, $\text{RMSE} = 29.2$ Elo), capturing the `~$0.06` fixed baseline inference-cost floor while converging to logarithmic scaling at higher spend:

$$\widehat{\text{Frontier Arena Score}} = 1269.8 + 79.3 \times \ln(\text{Arena Cost} + 0.063)$$

Each model's **Score Above Expected** ($\text{Arena Score} - \widehat{\text{Frontier Arena Score}}$) measures its Elo position relative to the best-in-class frontier: positive values push the frontier outward, while negative values measure the exact Elo gap behind the frontier at that price.

### Key Patterns & Takeaways

- **Only 8 Configurations Sit Above the Smooth Frontier Curve:** `Claude Fable 5.2 (low)` (`+45.8` at `$1.71`), `Muse Ember 1.1 (max)` (`+45.0` at `$0.03`), `Claude Fable 5.2 (medium)` (`+44.5` at `$2.06`), `Claude Fable 5.2 (high)` (`+22.1` at `$4.54`), `Muse Ember (max)` (`+21.0` at `$0.02`), `Muse Ember (xhigh)` (`+10.0` at `$0.02`), `Gemini 4 Neon (medium)` (`+4.0` at `$0.89`), and `GPT-6.1 Terra (high)` (`+1.9` at `$0.28`).
- **Mid-Effort Sweet Spots Beat `max` Almost Everywhere:** Pushing from `low`/`medium`/`high` to `max` multiplies cost faster than it adds Elo. `Claude Fable 5.2 (low)` (`+45.8`) and `medium` (`+44.5`) outpace `high` (`+22.1`), `xhigh` (`-12.9`), and `max` (`-34.6` vs. the frontier curve, despite holding the highest raw score of `1433`); similarly, `Gemini 4 Neon (medium)` (`+4.0`) beats `low` (`-9.4`), `high` (`-14.0`), and `xhigh` (`-40.1`).
- **Observed-Only Leaders:** Filtering strictly to observed rows, the closest-to-frontier models are `Muse Ember 1.1 (max)` (`+45.0`), `Muse Ember (max)` (`+21.0`), `GPT-6.1 Terra (medium)` (`-5.0`), `GPT-6.1 Sol (medium)` (`-20.5`), and `GPT-6 Luna (medium)` (`-22.0`).
- **Provider Distance to Frontier (Mean Elo vs. Frontier):** **Google** sits closest on average (`-48.4`, median `-38.2`), followed by **OpenAI** (`-69.3`, median `-73.1`), **Other** (`-77.6`, median `-68.3`), **Anthropic** (`-78.4`, wide spread from `Fable 5.2` at `+45.8` to legacy `Opus 5` at `-240.3`), **DeepSeek** (`-78.7`), and **Muse** (`-78.9`, spanning `Muse Ember 1.1` at `+45.0` to `Muse Wonder` at `-215.3`). Furthest behind the frontier sit **GLM** (`-184.9`) and **xAI** (`-229.3`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 94 model/effort configurations (37 observed on Arena, 57 with Artificial Analysis `AA Score` and `AA Cost` only).

- **Arena Score Imputation (Precision-Weighted Empirical Bayes):** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using **inverse-variance precision-weighted Empirical Bayes** slopes pooling each major provider's Linear Mixed Model (LMM) slope with the pure within-model fixed-effects slope (`5.566 ± 0.707` Elo/AA) — guarding against between-model confounding while capturing provider scaling differences (`Anthropic: 6.554` [`w=32.0%`], `Google: 5.753` [`w=27.8%`], `OpenAI: 4.946` [`w=57.8%`], `Other: 5.566` [pure within-model FE across heterogeneous labs]). Validated via leave-one-out CV on all 11 multi-anchor observed rows (`RMSE = 22.6` Elo, `MAE = 18.6` Elo — strongly outperforming unshrunk LMM at `28.7` while closely tracking pure FE at `20.1`).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\beta_{\text{cost}} = 0.9100 \pm 0.0624$) estimated by **iterated inverse-variance Weighted Least Squares (WLS)** across all $n = 36$ uncensored observed rows (excluding only left-censored `$0.01` display-floor rows). Each row is weighted by $1 / (\hat{\sigma}_{\text{model}}^2 + \sigma_{\text{round},i}^2)$, where $\sigma_{\text{round},i} = (\$0.005 / \sqrt{3}) / \text{Arena Cost}_i$ propagates 2-decimal dollar rounding into log-cost variance.

### 2. Pareto-Frontier Model Selection Diagnostics ($n = 15$ Frontier Configs)

Every frontier curve in both Python ([`frontier.py`](frontier.py)) and the interactive dashboard ([`docs/index.html`](docs/index.html)) is selected by minimizing Gaussian small-sample **$\text{AIC}_c$** ($k = k_{\text{reg}} + 1$ including $\sigma^2$, Burnham & Anderson 2002) across strictly increasing ($f'(C) > 0$), strictly concave ($f''(C) < 0$) diminishing-returns families fitted via exact 1D-profiled global OLS. Unconstrained polynomials are included below for diagnostics only because they violate monotonicity.

| Candidate Model | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Shifted Log ($1269.8 + 79.3\ln(C + 0.063)$)** | **3** | **Yes** | **0.9368** | **0.9263** | **29.16** | **24.57** | **113.2** | **43.38** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9351 | 0.9242 | 29.56 | 26.09 | 113.6 | 44.28 |
| Box-Cox Power Law ($760.6 + 512.8 \cdot C^{0.129}$) | 3 | Yes | 0.9338 | 0.9228 | 29.84 | 26.51 | 113.9 | 50.55 |
| Semi-Log ($1283.1 + 57.7\ln C$) | 2 | Yes | 0.9127 | 0.9060 | 34.27 | 30.37 | 114.2 | 39.15 |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.4958 | 0.4571 | 82.36 | 64.43 | 140.5 | — |

- **Why Shifted Log Wins Here:** Among monotone concave curves, Shifted Log achieves the lowest $\text{AIC}_c$ (`113.2`), highest $R^2$ (`0.9368`), lowest RMSE (`29.16` Elo), lowest MAE (`24.57` Elo), lower LOO-CV RMSE than Power Law (`43.38` vs. `50.55`), and stays strictly concave and finite down to $C = 0$ via its `$0.063` fixed cost floor.

### 3. Observed-Only Sensitivity, Uncertainty & Prompt-Caching Lens
- **Observed-Only Validation:** Running the identical $\text{AIC}_c$ selector exclusively on the **37 observed rows** (12 observed-frontier configs) selects Power Law (`879.7 + 362.9·C^0.157`, $R^2 = 0.9675$, $\text{RMSE} = 20.0$ Elo, $\text{AIC}_c = 85.6$) and yields a **Spearman rank correlation of $\rho = 0.9308$** with the full 94-row frontier residuals (full table in the `Observed Sensitivity` sheet of [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Imputation Uncertainty (`Score_SE`):** Within-model fixed-effects residual SD is `14.31` Elo, propagated with provider-specific Empirical Bayes slope SEs. Every imputed row carries `Score_SE` in the workbook and optional ±1 SE error bars in the [interactive dashboard](https://masonpetrosky.github.io/tokenomics/).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits. Applying published cache-read discounts (95% on Anthropic/Google/OpenAI, 90% on others) cuts effective API spend by ~45% (`Cached Cost (90% Hit)` column in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Pareto Frontier (15 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher Arena Score (ordered by cost):

| Overall Rank | Model | Effort | Arena Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| 35 | **GPT-6 Luna** | low | $0.01 | 1016 | 1062.9 | **-46.9** | Obs |
| 5 | **Muse Ember** | max | $0.02 | 1094 | 1073.0 | **+21.0** | Obs |
| 2 | **Muse Ember 1.1** | max | $0.03 | 1127 | 1082.0 | **+45.0** | Obs |
| 10 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1161.0 | **-5.0** | Obs |
| 8 | **GPT-6.1 Terra** | high | $0.28 | 1187 | 1185.1 | **+1.9** | Interp |
| 14 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199 | 1213.8 | **-14.8** | Interp |
| 11 | **Gemini 4 Neon** | low | $0.44 | 1206 | 1215.4 | **-9.4** | Extrap |
| 23 | **GPT-6.1 Sol** | high | $0.65 | 1215 | 1243.1 | **-28.1** | Interp |
| 26 | **GPT-6.1 Sol** | xhigh | $0.77 | 1224 | 1255.4 | **-31.4** | Interp |
| 7 | **Gemini 4 Neon** | medium | $0.89 | 1270 | 1266.0 | **+4.0** | Extrap |
| 13 | **Gemini 4 Neon** | high | $1.64 | 1298 | 1312.0 | **-14.0** | Extrap |
| 1 | **Claude Fable 5.2** | low | $1.71 | 1361 | 1315.2 | **+45.8** | Extrap |
| 3 | **Claude Fable 5.2** | medium | $2.06 | 1374 | 1329.5 | **+44.5** | Extrap |
| 4 | **Claude Fable 5.2** | high | $4.54 | 1413 | 1390.9 | **+22.1** | Extrap |
| 28 | **Claude Fable 5.2** | max | $12.06 | 1433 | 1467.6 | **-34.6** | Obs |

---

## Full Ranking Relative to Frontier (All 94 Configurations)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details>
<summary>Expand full 94-row ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | Frontier Expected | Elo vs. Frontier | Source | Pareto |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | **Claude Fable 5.2** | low | $1.71 | 1361 | 1315.2 | **+45.8** | Extrap | Yes |
| 2 | **Muse Ember 1.1** | max | $0.03 | 1127 | 1082.0 | **+45.0** | Obs | Yes |
| 3 | **Claude Fable 5.2** | medium | $2.06 | 1374 | 1329.5 | **+44.5** | Extrap | Yes |
| 4 | **Claude Fable 5.2** | high | $4.54 | 1413 | 1390.9 | **+22.1** | Extrap | Yes |
| 5 | **Muse Ember** | max | $0.02 | 1094 | 1073.0 | **+21.0** | Obs | Yes |
| 6 | **Muse Ember** | xhigh | $0.02 | 1083 | 1073.0 | **+10.0** | Extrap |  |
| 7 | **Gemini 4 Neon** | medium | $0.89 | 1270 | 1266.0 | **+4.0** | Extrap | Yes |
| 8 | **GPT-6.1 Terra** | high | $0.28 | 1187 | 1185.1 | **+1.9** | Interp | Yes |
| 9 | **GPT-6.1 Terra** | low | $0.08 | 1111 | 1115.9 | **-4.9** | Extrap |  |
| 10 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1161.0 | **-5.0** | Obs | Yes |
| 11 | **Gemini 4 Neon** | low | $0.44 | 1206 | 1215.4 | **-9.4** | Extrap | Yes |
| 12 | **Claude Fable 5.2** | xhigh | $7.10 | 1413 | 1425.9 | **-12.9** | Extrap |  |
| 13 | **Gemini 4 Neon** | high | $1.64 | 1298 | 1312.0 | **-14.0** | Extrap | Yes |
| 14 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199 | 1213.8 | **-14.8** | Interp | Yes |
| 15 | **Gemini 4 Hydrogen** | high | $0.97 | 1253 | 1272.4 | **-19.4** | Extrap |  |
| 16 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1218.5 | **-20.5** | Obs |  |
| 17 | **GPT-6 Luna** | medium | $0.03 | 1060 | 1082.0 | **-22.0** | Obs |  |
| 18 | **Gemini 4 Hydrogen** | medium | $0.45 | 1195 | 1217.0 | **-22.0** | Extrap |  |
| 19 | **Gemini 4 Carbon** | high | $2.26 | 1312 | 1336.7 | **-24.7** | Obs |  |
| 20 | **Gemini 4 Carbon** | medium | $1.95 | 1300 | 1325.3 | **-25.3** | Extrap |  |
| 21 | **GPT-6 Luna** | high | $0.05 | 1072 | 1097.3 | **-25.3** | Interp |  |
| 22 | **GPT-6.1 Sol** | low | $0.22 | 1144 | 1169.9 | **-25.9** | Extrap |  |
| 23 | **GPT-6.1 Sol** | high | $0.65 | 1215 | 1243.1 | **-28.1** | Interp | Yes |
| 24 | **GPT-6 Luna** | xhigh | $0.07 | 1080 | 1110.2 | **-30.2** | Interp |  |
| 25 | **GPT-6 Luna** | max | $0.11 | 1100 | 1131.0 | **-31.0** | Obs |  |
| 26 | **GPT-6.1 Sol** | xhigh | $0.77 | 1224 | 1255.4 | **-31.4** | Interp | Yes |
| 27 | **MiniMax-M4** | none given | $0.66 | 1211 | 1244.2 | **-33.2** | Obs |  |
| 28 | **Claude Fable 5.2** | max | $12.06 | 1433 | 1467.6 | **-34.6** | Obs | Yes |
| 29 | **GPT-6.1 Terra** | max | $0.99 | 1236 | 1274.0 | **-38.0** | Obs |  |
| 30 | **Gemini 4 Hydrogen** | xhigh | $1.56 | 1270 | 1308.2 | **-38.2** | Obs |  |
| 31 | **Gemini 4 Neon** | xhigh | $2.69 | 1310 | 1350.1 | **-40.1** | Obs |  |
| 32 | **Claude Opus 5.5** | xhigh | $4.57 | 1350 | 1391.4 | **-41.4** | Interp |  |
| 33 | **Claude Haiku 5.5** | low | $0.02 | 1029 | 1073.0 | **-44.0** | Extrap |  |
| 34 | **GPT-6.1 Sol** | max | $1.10 | 1237 | 1281.8 | **-44.8** | Obs |  |
| 35 | **GPT-6 Luna** | low | $0.01 | 1016 | 1062.9 | **-46.9** | Obs | Yes |
| 36 | **Claude Haiku 5.5** | medium | $0.08 | 1068 | 1115.9 | **-47.9** | Extrap |  |
| 37 | **Claude Haiku 5.5** | xhigh | $0.27 | 1134 | 1182.8 | **-48.8** | Extrap |  |
| 38 | **Claude Haiku 5.5** | high | $0.16 | 1101 | 1151.0 | **-50.0** | Obs |  |
| 39 | **MiMo-V2.6-Pro** | none given | $0.18 | 1104 | 1157.8 | **-53.8** | Obs |  |
| 40 | **Gemini 4 Carbon** | low | $2.11 | 1277 | 1331.4 | **-54.4** | Extrap |  |
| 41 | **Gemini 4 Hydrogen** | low | $0.22 | 1115 | 1169.9 | **-54.9** | Extrap |  |
| 42 | **Claude Opus 5.5** | high | $2.44 | 1283 | 1342.6 | **-59.6** | Obs |  |
| 43 | **DeepSeek V4.1 Flash 1017** | max | $0.18 | 1098 | 1157.8 | **-59.8** | Obs |  |
| 44 | **Gemini 4 Argon** | high | $1.23 | 1230 | 1290.2 | **-60.2** | Obs |  |
| 45 | **Claude Opus 5.5** | medium | $1.78 | 1257 | 1318.3 | **-61.3** | Extrap |  |
| 46 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 1116 | 1177.9 | **-61.9** | Extrap |  |
| 47 | **DeepSeek V4.1 Flash 1017** | high | $0.14 | 1081 | 1143.6 | **-62.6** | Extrap |  |
| 48 | **Claude Haiku 5.5** | max | $0.46 | 1147 | 1218.5 | **-71.5** | Extrap |  |
| 49 | **GPT-6.2 Sol** | medium | $0.52 | 1154 | 1227.1 | **-73.1** | Extrap |  |
| 50 | **Claude Sonnet 5.5** | high | $1.07 | 1206 | 1279.8 | **-73.8** | Obs |  |
| 51 | **Claude Opus 5.5** | max | $8.08 | 1361 | 1436.1 | **-75.1** | Obs |  |
| 52 | **GPT-6.2 Sol** | low | $0.24 | 1100 | 1175.3 | **-75.3** | Extrap |  |
| 53 | **GPT-6.2 Sol** | high | $0.68 | 1169 | 1246.3 | **-77.3** | Extrap |  |
| 54 | **GPT-6.2 Sol** | xhigh | $0.78 | 1174 | 1256.3 | **-82.3** | Extrap |  |
| 55 | **Claude Sonnet 5.5** | xhigh | $2.34 | 1257 | 1339.3 | **-82.3** | Interp |  |
| 56 | **Inkling 2 Small** | none given | $0.27 | 1100 | 1182.8 | **-82.8** | Obs |  |
| 57 | **Claude Opus 5.5** | low | $0.77 | 1172 | 1255.4 | **-83.4** | Extrap |  |
| 58 | **GPT-6 Luna** | non-reasoning | $0.05 | 1011 | 1097.3 | **-86.3** | Extrap |  |
| 59 | **Claude Sonnet 5.5** | medium | $0.54 | 1140 | 1229.8 | **-89.8** | Extrap |  |
| 60 | **Gemini 4 Argon** | medium | $1.48 | 1213 | 1304.2 | **-91.2** | Extrap |  |
| 61 | **Claude Sonnet 5.5** | low | $0.37 | 1108 | 1203.6 | **-95.6** | Extrap |  |
| 62 | **GPT-6.2 Astra** | low | $0.75 | 1153 | 1253.5 | **-100.5** | Extrap |  |
| 63 | **GPT-6.2 Sol** | max | $1.17 | 1179 | 1286.5 | **-107.5** | Obs |  |
| 64 | **GPT-6.2 Astra** | medium | $1.71 | 1207 | 1315.2 | **-108.2** | Extrap |  |
| 65 | **GPT-6.2 Astra** | high | $2.14 | 1222 | 1332.4 | **-110.4** | Extrap |  |
| 66 | **Claude Sonnet 5.5** | max | $5.03 | 1286 | 1398.9 | **-112.9** | Obs |  |
| 67 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.13 | 1026 | 1139.6 | **-113.6** | Extrap |  |
| 68 | **GPT-6.2 Astra** | xhigh | $2.55 | 1232 | 1346.0 | **-114.0** | Extrap |  |
| 69 | **GPT-6 Astra** | high | $3.77 | 1260 | 1376.3 | **-116.3** | Extrap |  |
| 70 | **GPT-6 Astra** | low | $1.78 | 1201 | 1318.3 | **-117.3** | Extrap |  |
| 71 | **GPT-6 Astra** | medium | $3.22 | 1245 | 1364.1 | **-119.1** | Extrap |  |
| 72 | **GPT-6 Astra** | xhigh | $4.21 | 1260 | 1385.0 | **-125.0** | Extrap |  |
| 73 | **Muse Spark 1.3** | max | $0.66 | 1113 | 1244.2 | **-131.2** | Obs |  |
| 74 | **Gemini 3.8 Flash** | medium | $0.76 | 1118 | 1254.4 | **-136.4** | Extrap |  |
| 75 | **Gemini 3.8 Flash** | high | $0.87 | 1124 | 1264.4 | **-140.4** | Obs |  |
| 76 | **Amazon Ergo** | none given | $0.31 | 1051 | 1191.8 | **-140.8** | Obs |  |
| 77 | **GPT-6.2 Astra** | max | $3.89 | 1232 | 1378.8 | **-146.8** | Obs |  |
| 78 | **GPT-6 Sol** | max | $2.03 | 1181 | 1328.4 | **-147.4** | Obs |  |
| 79 | **GPT-6 Astra** | max | $6.84 | 1270 | 1423.0 | **-153.0** | Obs |  |
| 80 | **Claude Fable 5.1** | high | $6.14 | 1260 | 1414.5 | **-154.5** | Extrap |  |
| 81 | **Claude Fable 5.1** | medium | $4.66 | 1234 | 1392.9 | **-158.9** | Extrap |  |
| 82 | **Claude Fable 5.1** | xhigh | $8.56 | 1280 | 1440.6 | **-160.6** | Extrap |  |
| 83 | **Claude Fable 5.1** | low | $3.82 | 1207 | 1377.4 | **-170.4** | Extrap |  |
| 84 | **GLM-5.4** | max | $0.99 | 1101 | 1274.0 | **-173.0** | Obs |  |
| 85 | **GLM-5.3** | low | $0.48 | 1044 | 1221.5 | **-177.5** | Extrap |  |
| 86 | **Claude Fable 5.1** | max | $10.08 | 1273 | 1453.5 | **-180.5** | Obs |  |
| 87 | **Muse Wonder** | high | $1.29 | 1091 | 1293.8 | **-202.8** | Extrap |  |
| 88 | **GLM-5.3** | max | $1.37 | 1094 | 1298.4 | **-204.4** | Obs |  |
| 89 | **Grok 4.7** | low | $1.47 | 1099 | 1303.7 | **-204.7** | Extrap |  |
| 90 | **Muse Wonder** | max | $1.90 | 1108 | 1323.3 | **-215.3** | Obs |  |
| 91 | **Grok 4.6** | xhigh | $2.03 | 1102 | 1328.4 | **-226.4** | Obs |  |
| 92 | **Grok 4.7** | high | $2.90 | 1121 | 1355.9 | **-234.9** | Extrap |  |
| 93 | **Claude Opus 5** | max | $7.05 | 1185 | 1425.3 | **-240.3** | Obs |  |
| 94 | **Grok 4.7** | xhigh | $3.57 | 1121 | 1372.1 | **-251.1** | Obs |  |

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
