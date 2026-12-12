# Tokenomics: Arena Score vs. Cost Value Analysis (≥20% Win Rate Cohort)

A reproducible statistical analysis of frontier-class LLM intelligence-per-dollar across **53 model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold against the current #1 model** ($S \ge S_{\max} - 400\log_{10}(4) \approx S_{\max} - 240.8$, currently **≥1190.2 Elo** vs. `Claude Fable 5.2 (max)` at `1431`; 15 unique models: 18 observed on Arena + 35 imputed using all 100 rows / 38 observed anchors for calibration), using **Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, toggle Observed-only / ±1 SE (score + cost) error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate): Rubin MI Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

Restricting the frontier analysis dynamically to models with at least a **20% implied Elo win rate against the #1 model** (`≥1190.2` Elo today, automatically sliding upward as the frontier advances) prevents ultra-cheap micro-models (`$0.01–$0.03`, `1000–1120` Elo) from skewing the diminishing-returns slope for daily-driver frontier models. Across the $M = 1{,}000$ Rubin MI draws (averaging **7.1 Pareto configs** per draw, **8** on full-precision point estimates; mean frontier $\text{RMSE} = 23.0$ Elo, point $\text{RMSE} = 14.8$ Elo), **Semi-Log** ($1344.5 + 41.7\ln C$) carries **`98.3%`** mean MI Akaike weight (`Box-Cox` `0.8%`, `Shifted Log` `0.8%`).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **Two Families Define the Frontier:** `GPT-6.3 Astra` and `Claude Fable 5.2` hold all **8** point-estimate Pareto spots and the top **10** overall ranks. Four configurations sit above the Rubin MI frontier curve: `GPT-6.3 Astra (medium)` (`+18.3 ± 20.3`, `99.1%` Pareto at `$0.78`), `GPT-6.3 Astra (high)` (`+8.0 ± 22.7` at `$1.41`), `Claude Fable 5.2 (medium)` (`+7.6 ± 21.7` at `$1.88`), and `Claude Fable 5.2 (low)` (`+7.1 ± 23.2` at `$1.56`).
- **Mid-Effort Sweet Spots Beat `max` and `persistent`:** `GPT-6.3 Astra (medium)` (`+18.3`) and `high` (`+8.0`) clearly outpace `xhigh` (`-2.8`), `low` (`-8.6`), `max` (`-32.0` at `$4.00`), and `persistent` (`-79.8` at `$10.94`). Likewise, `Claude Fable 5.2 (medium/low/high)` (`+7.6` / `+7.1` / `-3.6`) beat `xhigh` (`-26.3`) and `max` (`-41.2` at `$10.99`).
- **Observed-Only Leaders (≥1190 Elo):** Filtering strictly to observed rows, the top configs on the full MI frontier are `GPT-6.3 Astra (max)` (`-32.0` at `$4.00`, score `1385`), `Claude Fable 5.2 (max)` (`-41.2` at `$10.99`, score `1431`), `Gemini 4 Neon (xhigh)` (`-74.9`), `Gemini 4 Carbon (high)` (`-76.1`), and `Claude Opus 5.5 (max)` (`-93.1`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **Google** (`-89.7`, median `-83.3`), **OpenAI** (`-105.5`, median `-104.7`), **Other** (`-107.5`, median `-107.5`), **Anthropic** (`-111.2`, median `-129.8`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (Full Dataset Calibration → ≥20% Win-Rate Cohort)
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 100 model/effort configurations (38 observed on Arena, 62 with Artificial Analysis `AA Score` and `AA Cost` only). Imputation slopes are fitted across **all 38 observed anchors** for maximum statistical precision before filtering the frontier & ranking cohort dynamically to **53 configurations with ≥20% implied win rate vs. #1** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo; 18 observed, 35 imputed).

- **Arena Score Imputation (Pure Within-Model Fixed Effects):** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using the **pure within-model Fixed Effects slope** ($\hat{\beta}_W = 5.3584 \pm 0.7391$ Elo/AA, $\text{df} = 5$, residual SD $\hat{\sigma}_y = 14.97$ Elo; LOO-CV `RMSE = 22.00` Elo, `MAE = 18.38` Elo).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9095 \pm 0.0526$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1368$, $n = 37$ uncensored rows).

### 2. Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In every correlated MI draw, [`frontier.py`](frontier.py) fits three strictly increasing, strictly concave families (`Semi-Log`, `Box-Cox Power Law` with $p \in [0, 0.25]$, and `Shifted Log`) to the cohort Pareto frontier and combines them via Gaussian small-sample **$\text{AIC}_c$ Akaike weights**:

| Candidate Model (Point-Estimate Pareto Frontier, $n = 8$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1344.5 + 41.7\ln C$)** | **2** | **Yes** | **0.8909** | **0.8727** | **14.83** | **14.00** | **55.1** | **98.2%** | **24.29** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9546 | 0.9364 | 9.57 | 7.03 | 57.5 | — | 23.79 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8909** | **0.8472** | **14.83** | **14.00** | **64.5** | **0.9%** | **24.29** |
| **Shifted Log ($1344.5 + 41.7\ln(C + 0.000)$)** | **3** | **Yes** | **0.8909** | **0.8472** | **14.83** | **14.00** | **64.5** | **0.9%** | **24.29** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.5299 | 0.4515 | 30.78 | 22.91 | 66.8 | — | — |

### 3. Observed-Only Sensitivity & Prompt-Caching Lens
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **18 observed cohort rows** (8 observed-frontier configs) yields `Semi-Log 97.8%` ($R^2 = 0.9737$, $\text{RMSE} = 12.6$ Elo) and a **Spearman rank correlation of $\rho = 0.8328$** with the full 53-row Rubin MI residuals (`Observed Sensitivity` sheet in [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits, cutting effective API spend by ~45% (`Cached Cost (90% Hit)` in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Point-Estimate Pareto Frontier (8 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 7 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1281.8 | **-8.6** | [-43.0, +35.6] | 99.1% | Extrap |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1328.9 | **+18.3** | [-19.9, +64.2] | 99.1% | Extrap |
| 2 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1361.1 | **+8.0** | [-36.1, +52.1] | 64.7% | Extrap |
| 4 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1366.1 | **+7.1** | [-38.0, +54.3] | 54.9% | Extrap |
| 3 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1376.1 | **+7.6** | [-37.8, +45.3] | 52.1% | Extrap |
| 9 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1417.0 | **-32.0** | [-88.9, -2.6] | 16.4% | Obs |
| 6 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1419.0 | **-3.6** | [-39.0, +23.5] | 81.8% | Extrap |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1472.2 | **-41.2** | [-133.4, +1.1] | 63.3% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 53 Configurations ≥1190.2 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details open>
<summary>All 53 frontier-class (≥20% win rate / ≥1190.2 Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1328.9 | **+18.3** | [-19.9, +64.2] | 99.1% | Extrap |
| 2 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1361.1 | **+8.0** | [-36.1, +52.1] | 64.7% | Extrap |
| 3 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1376.1 | **+7.6** | [-37.8, +45.3] | 52.1% | Extrap |
| 4 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1366.1 | **+7.1** | [-38.0, +54.3] | 54.9% | Extrap |
| 5 | **GPT-6.3 Astra** | xhigh | $1.92 | 1374.3 | 1377.7 | **-2.8** | [-58.7, +38.6] | 36.8% | Extrap |
| 6 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1419.0 | **-3.6** | [-39.0, +23.5] | 81.8% | Extrap |
| 7 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1281.8 | **-8.6** | [-43.0, +35.6] | 99.1% | Extrap |
| 8 | **Claude Fable 5.2** | xhigh | $6.47 | 1414.9 | 1443.4 | **-26.3** | [-88.9, +7.7] | 50.2% | Extrap |
| 9 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1417.0 | **-32.0** | [-88.9, -2.6] | 16.4% | Obs |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1472.2 | **-41.2** | [-133.4, +1.1] | 63.3% | Obs |
| 11 | **Gemini 4 Neon** | medium | $0.84 | 1280.5 | 1332.1 | **-50.6** | [-108.9, +8.2] | 24.9% | Extrap |
| 12 | **Gemini 4 Neon** | high | $1.56 | 1307.3 | 1365.4 | **-57.3** | [-118.2, -0.9] | 2.7% | Extrap |
| 13 | **Gemini 4 Neon** | low | $0.42 | 1221.5 | 1294.2 | **-72.3** | [-138.8, -6.2] | 19.1% | Extrap |
| 14 | **Claude Opus 5.5** | xhigh | $4.47 | 1349.9 | 1422.7 | **-72.4** | [-144.0, -18.0] | 1.3% | Interp |
| 15 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1392.6 | **-74.6** | [-117.9, -45.1] | 0.0% | Obs |
| 16 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1385.0 | **-76.0** | [-114.8, -46.0] | 0.0% | Obs |
| 17 | **Gemini 4 Carbon** | medium | $1.92 | 1298.3 | 1377.1 | **-78.9** | [-141.4, -23.8] | 0.3% | Extrap |
| 18 | **Gemini 4 Hydrogen** | high | $0.94 | 1249.9 | 1338.0 | **-87.6** | [-151.7, -19.0] | 4.8% | Extrap |
| 19 | **GPT-6.3 Astra** | persistent | $10.94 | 1379.6 | 1471.6 | **-91.7** | [-206.4, -23.7] | 2.5% | Extrap |
| 20 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1454.3 | **-93.3** | [-173.5, -56.6] | 0.0% | Obs |
| 21 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199.6 | 1294.3 | **-94.0** | [-159.5, -19.3] | 14.8% | Interp |
| 22 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1364.1 | **-98.1** | [-135.4, -63.9] | 0.0% | Obs |
| 23 | **Gemini 4 Hydrogen** | medium | $0.44 | 1196.3 | 1296.0 | **-99.6** | [-167.8, -27.5] | 11.5% | Extrap |
| 24 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1298.8 | **-100.8** | [-152.4, -42.0] | 2.8% | Obs |
| 25 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1339.6 | **-102.6** | [-140.7, -61.1] | 0.2% | Obs |
| 26 | **GPT-6.1 Sol** | high | $0.66 | 1214.9 | 1318.2 | **-103.5** | [-163.2, -32.8] | 2.7% | Interp |
| 27 | **Gemini 4 Carbon** | low | $2.08 | 1276.8 | 1381.7 | **-104.5** | [-169.9, -47.5] | 0.0% | Extrap |
| 28 | **GPT-6.1 Sol** | xhigh | $0.80 | 1223.3 | 1328.4 | **-104.7** | [-167.0, -40.9] | 1.4% | Interp |
| 29 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1388.6 | **-105.6** | [-146.1, -75.7] | 0.0% | Obs |
| 30 | **MiniMax-M4** | none given | $0.66 | 1211 | 1318.5 | **-107.5** | [-152.2, -57.5] | 0.1% | Obs |
| 31 | **Claude Opus 5.5** | medium | $1.74 | 1261.6 | 1371.6 | **-109.6** | [-170.2, -52.5] | 0.1% | Extrap |
| 32 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1349.3 | **-113.3** | [-149.4, -75.5] | 0.0% | Obs |
| 33 | **Gemini 4 Argon** | high | $1.23 | 1227 | 1352.5 | **-125.5** | [-162.2, -88.5] | 0.0% | Obs |
| 34 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1341.8 | **-129.8** | [-167.4, -89.3] | 0.0% | Obs |
| 35 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1253.1 | 1385.3 | **-131.5** | [-193.7, -78.4] | 0.0% | Interp |
| 36 | **Claude Opus 5.5** | low | $0.76 | 1191.9 | 1326.8 | **-133.5** | [-192.9, -64.4] | 0.1% | Extrap |
| 37 | **Gemini 4 Argon** | medium | $1.48 | 1210.9 | 1362.1 | **-151.7** | [-213.5, -85.5] | 0.0% | Extrap |
| 38 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1428.2 | **-152.2** | [-216.7, -122.3] | 0.0% | Obs |
| 39 | **GPT-6 Astra** | high | $3.77 | 1259.3 | 1413.8 | **-154.8** | [-227.1, -94.1] | 0.0% | Extrap |
| 40 | **GPT-6.2 Astra** | xhigh | $2.36 | 1231.0 | 1388.3 | **-157.5** | [-219.6, -98.4] | 0.0% | Extrap |
| 41 | **GPT-6.2 Astra** | high | $1.98 | 1220.3 | 1379.4 | **-159.3** | [-221.4, -101.3] | 0.0% | Extrap |
| 42 | **GPT-6 Astra** | xhigh | $4.21 | 1259.3 | 1420.1 | **-160.0** | [-236.1, -101.9] | 0.0% | Extrap |
| 43 | **GPT-6 Astra** | medium | $3.22 | 1243.2 | 1405.2 | **-161.5** | [-226.4, -104.4] | 0.0% | Extrap |
| 44 | **GPT-6.2 Astra** | medium | $1.58 | 1204.2 | 1366.7 | **-162.0** | [-219.2, -103.3] | 0.0% | Extrap |
| 45 | **Claude Fable 5.1** | high | $5.57 | 1267.3 | 1435.9 | **-168.7** | [-250.3, -111.6] | 0.0% | Extrap |
| 46 | **Claude Fable 5.1** | xhigh | $7.75 | 1283.4 | 1453.6 | **-169.7** | [-260.7, -108.4] | 0.0% | Extrap |
| 47 | **Claude Fable 5.1** | medium | $4.22 | 1245.8 | 1420.5 | **-174.1** | [-251.2, -119.3] | 0.0% | Extrap |
| 48 | **GPT-6 Astra** | max | $6.84 | 1270 | 1446.3 | **-176.3** | [-251.2, -142.2] | 0.0% | Obs |
| 49 | **GPT-6 Astra** | low | $1.78 | 1195.0 | 1372.9 | **-177.0** | [-237.3, -122.6] | 0.0% | Extrap |
| 50 | **GPT-6.2 Astra** | max | $3.60 | 1231 | 1411.2 | **-180.2** | [-232.9, -151.1] | 0.0% | Obs |
| 51 | **Claude Fable 5.1** | low | $3.46 | 1224.4 | 1409.7 | **-183.9** | [-258.5, -127.8] | 0.0% | Extrap |
| 52 | **Claude Fable 5.1** | max | $9.13 | 1278 | 1462.0 | **-184.0** | [-269.7, -145.0] | 0.0% | Obs |
| 53 | **Claude Opus 5** | max | $6.68 | 1197 | 1445.0 | **-248.0** | [-322.2, -214.3] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
