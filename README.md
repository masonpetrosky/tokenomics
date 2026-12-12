# Tokenomics: Arena Score vs. Cost Value Analysis (1200+ Elo)

A reproducible statistical analysis of frontier-class LLM intelligence-per-dollar across **47 model/effort configurations scoring ≥1200 Elo** (14 unique models: 16 observed on Arena + 31 imputed from Artificial Analysis benchmarks using all 100 rows / 38 observed anchors for calibration), using **Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, toggle Observed-only / ±1 SE (score + cost) error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (1200+ Elo): Rubin MI Akaike Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

Restricting the frontier analysis to **1200+ Elo** models prevents ultra-cheap micro-models (`$0.01–$0.03`, `1000–1120` Elo) from skewing the diminishing-returns slope for daily-driver frontier models, cutting frontier RMSE by more than half. Across the $M = 1{,}000$ Rubin MI draws (averaging **6.8 Pareto configs** per draw, **8** on full-precision point estimates; mean frontier $\text{RMSE} = 20.6$ Elo, point $\text{RMSE} = 14.8$ Elo), **Semi-Log** ($1344.5 + 41.7\ln C$) carries **`98.8%`** mean MI Akaike weight (`Box-Cox` `0.6%`, `Shifted Log` `0.6%`).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **Two Families Define the 1200+ Elo API Frontier:** `GPT-6.3 Astra` and `Claude Fable 5.2` hold all **8** point-estimate Pareto spots and the top **10** overall ranks. Four configurations sit above the Rubin MI frontier curve: `GPT-6.3 Astra (medium)` (`+14.4 ± 17.7`, `99.1%` Pareto at `$0.78`), `Claude Fable 5.2 (medium)` (`+6.1 ± 21.3` at `$1.88`), `GPT-6.3 Astra (high)` (`+5.8 ± 21.7` at `$1.41`), and `Claude Fable 5.2 (low)` (`+5.0 ± 22.7` at `$1.56`).
- **Mid-Effort Sweet Spots Beat `max` and `persistent`:** `GPT-6.3 Astra (medium)` (`+14.4`) and `high` (`+5.8`) clearly outpace `xhigh` (`-4.1`), `low` (`-14.8`), `max` (`-31.4` at `$4.00`), and `persistent` (`-76.8` at `$10.94`). Likewise, `Claude Fable 5.2 (medium/low/high)` (`+6.1` / `+5.0` / `-2.9`) beat `xhigh` (`-24.3`) and `max` (`-37.7` at `$10.99`).
- **Observed-Only Leaders (1200+ Elo):** Filtering strictly to observed rows, the top configs on the full MI frontier are `GPT-6.3 Astra (max)` (`-31.4` at `$4.00`, score `1385`), `Claude Fable 5.2 (max)` (`-37.7` at `$10.99`, score `1431`), `Gemini 4 Neon (xhigh)` (`-75.4`), `Gemini 4 Carbon (high)` (`-77.2`), and `Claude Opus 5.5 (max)` (`-90.8`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **Google** sits closest on average (`-91.4`, median `-80.5`), followed by **Anthropic** (`-101.4`, spanning `Fable 5.2 (medium)` at `+6.1` to `Fable 5.1 (low)` at `-183.7`), **OpenAI** (`-104.0`, spanning `GPT-6.3 Astra (medium)` at `+14.4` to `GPT-6.2 Astra (max)` at `-180.0`), and **Other** (`MiniMax-M4` at `-112.4`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (Full Dataset Calibration → 1200+ Elo Cohort)
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 100 model/effort configurations (38 observed on Arena, 62 with Artificial Analysis `AA Score` and `AA Cost` only). Imputation slopes are fitted across **all 38 observed anchors** for maximum statistical precision before filtering the frontier & ranking cohort to **47 configurations scoring ≥1200 Elo** (16 observed, 31 imputed).

- **Arena Score Imputation (Pure Within-Model Fixed Effects):** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using the **pure within-model Fixed Effects slope** ($\hat{\beta}_W = 5.3584 \pm 0.7391$ Elo/AA, $\text{df} = 5$, residual SD $\hat{\sigma}_y = 14.97$ Elo; LOO-CV `RMSE = 22.00` Elo, `MAE = 18.38` Elo).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9095 \pm 0.0526$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1368$, $n = 37$ uncensored rows).

### 2. Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In every correlated MI draw, [`frontier.py`](frontier.py) fits three strictly increasing, strictly concave families (`Semi-Log`, `Box-Cox Power Law` with $p \in [0, 0.25]$, and `Shifted Log`) to the 1200+ Elo Pareto frontier and combines them via Gaussian small-sample **$\text{AIC}_c$ Akaike weights**:

| Candidate Model (Point-Estimate Pareto Frontier, $n = 8$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1344.5 + 41.7\ln C$)** | **2** | **Yes** | **0.8909** | **0.8727** | **14.83** | **14.00** | **55.1** | **98.2%** | **24.29** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9546 | 0.9364 | 9.57 | 7.03 | 57.5 | — | 23.79 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8909** | **0.8472** | **14.83** | **14.00** | **64.5** | **0.9%** | **24.29** |
| **Shifted Log ($1344.5 + 41.7\ln(C + 0.000)$)** | **3** | **Yes** | **0.8909** | **0.8472** | **14.83** | **14.00** | **64.5** | **0.9%** | **24.29** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.5299 | 0.4515 | 30.78 | 22.91 | 66.8 | — | — |

### 3. Observed-Only Sensitivity & Prompt-Caching Lens
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **16 observed 1200+ Elo rows** (7 observed-frontier configs) yields `Semi-Log 99.8%` ($R^2 = 0.9730$, $\text{RMSE} = 12.0$ Elo) and a **Spearman rank correlation of $\rho = 0.7824$** with the full 47-row Rubin MI residuals (`Observed Sensitivity` sheet in [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits, cutting effective API spend by ~45% (`Cached Cost (90% Hit)` in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Point-Estimate Pareto Frontier (8 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 7 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1288.0 | **-14.8** | [-44.6, +19.3] | 99.2% | Extrap |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1332.9 | **+14.4** | [-20.4, +52.6] | 99.1% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1363.3 | **+5.8** | [-36.8, +45.8] | 64.7% | Extrap |
| 4 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1368.1 | **+5.0** | [-39.4, +49.7] | 54.9% | Extrap |
| 2 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1377.6 | **+6.1** | [-38.5, +41.6] | 52.1% | Extrap |
| 9 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1416.4 | **-31.4** | [-86.2, -2.8] | 16.4% | Obs |
| 5 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1418.3 | **-2.9** | [-37.2, +23.2] | 81.8% | Extrap |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1468.7 | **-37.7** | [-123.7, +1.9] | 63.3% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 47 Configurations ≥1200 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details open>
<summary>All 47 frontier-class (1200+ Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1332.9 | **+14.4** | [-20.4, +52.6] | 99.1% | Extrap |
| 2 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1377.6 | **+6.1** | [-38.5, +41.6] | 52.1% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1363.3 | **+5.8** | [-36.8, +45.8] | 64.7% | Extrap |
| 4 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1368.1 | **+5.0** | [-39.4, +49.7] | 54.9% | Extrap |
| 5 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1418.3 | **-2.9** | [-37.2, +23.2] | 81.8% | Extrap |
| 6 | **GPT-6.3 Astra** | xhigh | $1.92 | 1374.3 | 1379.1 | **-4.1** | [-58.3, +35.0] | 36.8% | Extrap |
| 7 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1288.0 | **-14.8** | [-44.6, +19.3] | 99.2% | Extrap |
| 8 | **Claude Fable 5.2** | xhigh | $6.47 | 1414.9 | 1441.4 | **-24.3** | [-82.5, +8.6] | 50.2% | Extrap |
| 9 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1416.4 | **-31.4** | [-86.2, -2.8] | 16.4% | Obs |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1468.7 | **-37.7** | [-123.7, +1.9] | 63.3% | Obs |
| 11 | **Gemini 4 Neon** | medium | $0.84 | 1280.5 | 1335.9 | **-54.4** | [-111.6, +2.9] | 24.9% | Extrap |
| 12 | **Gemini 4 Neon** | high | $1.56 | 1307.3 | 1367.5 | **-59.4** | [-118.4, -3.8] | 2.7% | Extrap |
| 13 | **Claude Opus 5.5** | xhigh | $4.47 | 1349.9 | 1421.9 | **-71.6** | [-138.2, -18.2] | 1.3% | Interp |
| 14 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1393.4 | **-75.4** | [-115.7, -46.7] | 0.0% | Obs |
| 15 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1386.2 | **-77.2** | [-114.7, -47.5] | 0.0% | Obs |
| 16 | **Gemini 4 Neon** | low | $0.42 | 1221.5 | 1300.0 | **-78.1** | [-146.4, -13.0] | 20.4% | Extrap |
| 17 | **Gemini 4 Carbon** | medium | $1.92 | 1298.3 | 1378.7 | **-80.5** | [-141.4, -26.9] | 0.3% | Extrap |
| 18 | **GPT-6.3 Astra** | persistent | $10.94 | 1379.6 | 1468.0 | **-88.1** | [-195.3, -22.2] | 2.5% | Extrap |
| 19 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1451.8 | **-90.8** | [-168.1, -56.0] | 0.0% | Obs |
| 20 | **Gemini 4 Hydrogen** | high | $0.94 | 1249.9 | 1341.8 | **-91.4** | [-153.9, -24.3] | 4.8% | Extrap |
| 21 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1366.4 | **-100.4** | [-135.8, -68.3] | 0.0% | Obs |
| 22 | **Gemini 4 Carbon** | low | $2.08 | 1276.8 | 1383.0 | **-105.8** | [-169.9, -53.4] | 0.0% | Extrap |
| 23 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1343.3 | **-106.3** | [-141.6, -68.9] | 0.2% | Obs |
| 24 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1389.6 | **-106.6** | [-145.5, -77.4] | 0.0% | Obs |
| 25 | **GPT-6.1 Sol** | high | $0.66 | 1214.9 | 1323.1 | **-108.3** | [-164.4, -37.8] | 3.0% | Interp |
| 26 | **GPT-6.1 Sol** | xhigh | $0.80 | 1223.3 | 1332.7 | **-109.0** | [-167.4, -49.3] | 1.5% | Interp |
| 27 | **Claude Opus 5.5** | medium | $1.74 | 1261.6 | 1373.5 | **-111.4** | [-170.2, -56.1] | 0.1% | Extrap |
| 28 | **MiniMax-M4** | none given | $0.66 | 1211 | 1323.4 | **-112.4** | [-152.8, -66.8] | 0.2% | Obs |
| 29 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1352.5 | **-116.5** | [-151.0, -81.9] | 0.0% | Obs |
| 30 | **Gemini 4 Argon** | high | $1.23 | 1227 | 1355.5 | **-128.5** | [-163.5, -94.4] | 0.0% | Obs |
| 31 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1253.1 | 1386.4 | **-132.6** | [-193.6, -80.7] | 0.0% | Interp |
| 32 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1345.3 | **-133.3** | [-168.3, -96.5] | 0.0% | Obs |
| 33 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1427.0 | **-151.0** | [-212.6, -122.3] | 0.0% | Obs |
| 34 | **Gemini 4 Argon** | medium | $1.48 | 1210.9 | 1364.6 | **-154.2** | [-213.5, -93.3] | 0.0% | Extrap |
| 35 | **GPT-6 Astra** | high | $3.77 | 1259.3 | 1413.4 | **-154.4** | [-224.0, -94.3] | 0.0% | Extrap |
| 36 | **GPT-6.2 Astra** | xhigh | $2.36 | 1231.0 | 1389.3 | **-158.6** | [-219.4, -100.0] | 0.0% | Extrap |
| 37 | **GPT-6 Astra** | xhigh | $4.21 | 1259.3 | 1419.3 | **-159.2** | [-233.5, -102.0] | 0.0% | Extrap |
| 38 | **GPT-6.2 Astra** | high | $1.98 | 1220.3 | 1380.9 | **-160.8** | [-220.8, -103.2] | 0.0% | Extrap |
| 39 | **GPT-6 Astra** | medium | $3.22 | 1243.2 | 1405.2 | **-161.5** | [-225.6, -104.7] | 0.0% | Extrap |
| 40 | **GPT-6.2 Astra** | medium | $1.58 | 1204.2 | 1368.9 | **-164.2** | [-219.7, -107.1] | 0.0% | Extrap |
| 41 | **Claude Fable 5.1** | xhigh | $7.75 | 1283.4 | 1451.1 | **-167.1** | [-258.4, -107.7] | 0.0% | Extrap |
| 42 | **Claude Fable 5.1** | high | $5.57 | 1267.3 | 1434.3 | **-167.2** | [-242.8, -111.1] | 0.0% | Extrap |
| 43 | **Claude Fable 5.1** | medium | $4.22 | 1245.8 | 1419.7 | **-173.3** | [-244.5, -119.1] | 0.0% | Extrap |
| 44 | **GPT-6 Astra** | max | $6.84 | 1270 | 1444.2 | **-174.2** | [-247.4, -141.6] | 0.0% | Obs |
| 45 | **GPT-6.2 Astra** | max | $3.60 | 1231 | 1411.0 | **-180.0** | [-232.1, -151.7] | 0.0% | Obs |
| 46 | **Claude Fable 5.1** | max | $9.13 | 1278 | 1459.1 | **-181.1** | [-262.1, -144.3] | 0.0% | Obs |
| 47 | **Claude Fable 5.1** | low | $3.46 | 1224.4 | 1409.5 | **-183.7** | [-253.9, -127.8] | 0.0% | Extrap |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
