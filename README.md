# Tokenomics: Arena Score vs. Cost Value Analysis (≥20% Win Rate Cohort)

On **December 15, 2026**, the [Agent Arena Index](https://arena.ai/leaderboard/agent) reported **1,433** for Claude Fable 5.2 (max), the highest score in the dataset. The 20% implied win-rate cutoff is now **1,192.2 Elo**. After excluding superseded generations, **32 configurations across 9 models** qualify. Arena supplies scores and median costs per task for 12 of them. The other 20 are estimates based on the same models at different effort settings.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, switch between `50/50 Briefcase Pairwise Elo` (default MI), `Analytical Quality Elo Only`, `Presentation Elo Only`, and `Full AA Index Only`, sweep the Effort-Scaling Slope ($\beta$) live, toggle Observed-only / ±1 SE error bars, and drag per-model subscription subsidy sliders.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (≥1192.2 Elo / ≥20% Win Rate): Rubin MI Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

**Claude Fable 5.2 leads on estimated API value at medium and low effort.** Medium scores 32.7 Elo above the fitted cost frontier at `$1.85` per task. Low scores 32.6 above it at `$1.53`. The 0.1-point gap is small relative to the uncertainty in both estimates. Arena measures only max effort for this model.

- **Observed results.** Among measured configurations, Gemini 4 Neon (xhigh) ranks highest against the full frontier at 1,331 Elo and `$2.55` per task. GPT-6.3 Astra (max) scores 9 points higher at `$4.25`. Its score fell from 1,385 to 1,340 and its median cost rose from `$4.00`.
- **Cohort changes.** Gemini 4 Neon (low) enters at an estimated 1,202.3 Elo and `$0.41`. MiniMax-M4 falls below the cutoff at 1,183. GPT-6.1 Sol (medium) is the least expensive observed configuration that qualifies, at `$0.44` and 1,197 Elo.
- **Provider averages.** Across qualifying configurations, the mean and median Elo differences from the frontier are −36.8 and −40.6 for Google, −51.6 and −45.7 for OpenAI, and −53.6 and −76.6 for Anthropic.

The point estimates put **11 configurations** on the Pareto frontier. Across 1,000 multiple imputation (MI) draws, the frontier averages **8.7 configurations** and 27.05 Elo root mean squared error (RMSE). The semi-log curve receives 94.2% of the mean Akaike weight, followed by shifted log at 3.0% and Box-Cox at 2.9%. Percentages are rounded independently.

**MI Elo vs. Frontier** is the average difference between a configuration’s score and the fitted score at its cost across draws. Positive values indicate higher scores than the curve predicts. The tables show the 95% interval across draws and the fraction of draws in which no other configuration offers an equal or better score at a lower cost, `P(Pareto)`.

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (50/50 AA-Briefcase Pairwise Elo FE → Active ≥20% Win-Rate Cohort)
The [source workbook](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) and [AA-Briefcase scores](data/aa_briefcase_elo.csv) cover 100 model and effort combinations. The 38 observed rows use the overall **[Agent Arena Index](https://arena.ai/leaderboard/agent)** and **P50 cost per task** in USD, rounded to whole points and cents as displayed. The December 15 snapshot includes 78 Arena entries. Matching requires the same model version and effort. For example, the DeepSeek V4.1 Flash 1017 row uses the [October 17 version](https://arena.ai/leaderboard/agent/models/deepseek-v4.1-flash-20261017-max-wzul), which is distinct from the December 14 release. The other 62 rows retain blank Arena inputs for imputation.

The threshold is $S \ge 1433 - 400\log_{10}(4) \approx 1192.2$. Fifteen otherwise qualifying configurations belong to superseded models (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra` and `GPT-6.2 Astra`). GPT-6.1 Sol remains eligible because it outscores GPT-6.2 Sol. The 32 active configurations include 12 observations, 5 interpolations and 15 extrapolations.

- **Arena scores.** The within-model fixed-effects regression uses the average of `Analytical_Quality_Elo` and `Presentation_Elo`, omitting rubric pass rate. Calibration uses observed scores of at least 1,100 Elo. The slope is $\hat{\beta}_{\text{PW}} = 0.3049 \pm 0.0610$ Arena points per Briefcase point ($\text{df}=3$, residual SD 17.93 Elo).
- **Leave-one-out validation.** Among 8 observations from models with multiple qualifying anchors, analytical quality alone has the lowest RMSE at 27.65 Elo (MAE 23.20). The default 50/50 average is close at 27.89 (25.62). Presentation alone scores 28.93 (28.17), AA Score 29.79 (26.89) and the Briefcase score with rubric 32.82 (27.52). The small sample limits how precisely these differences can be estimated.
- **Arena costs.** The model interpolates log costs between uncensored same-model anchors above `$0.01`. For extrapolation, the within-model weighted log-log cost elasticity is $\hat{\beta}_{\text{cost}} = 0.9168 \pm 0.0475$ ($\text{df}=4$, log-cost residual SD 0.1234, 37 uncensored rows). The weights account for rounding to cents.

### 2. Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In each of 1,000 simulations, [`analyze.py`](analyze.py) draws shared score and cost slopes from positive-truncated Student-$t$ distributions with 3 and 4 degrees of freedom, respectively. Observed inputs stay fixed. [`frontier.py`](frontier.py) fits semi-log, Box-Cox power and shifted log curves to the Pareto frontier and combines them using small-sample Gaussian $\text{AIC}_c$ weights. The point-estimate fit has an RMSE of 26.67 Elo. The log-quadratic fit is shown for comparison only. It turns downward above `$16.93` per task, outside the range of the fitted points.

| Candidate Model (Point-Estimate Pareto Frontier, $n = 11$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1277.5 + 77.1\ln C$)** | **2** | **Yes** | **0.8896** | **0.8774** | **26.67** | **21.34** | **81.7** | **87.3%** | **32.48** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9334 | 0.9168 | 20.71 | 17.34 | 81.3 | — | 30.25 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8896** | **0.8620** | **26.67** | **21.34** | **86.9** | **6.4%** | **32.48** |
| **Shifted Log ($1277.5 + 77.1\ln(C + 0.000)$)** | **3** | **Yes** | **0.8896** | **0.8620** | **26.67** | **21.34** | **86.9** | **6.4%** | **32.48** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.6238 | 0.5820 | 49.24 | 43.29 | 95.2 | — | — |

### 3. Observed-Only & Imputer Sensitivity
Refitting only the 12 observed configurations puts 8 on the Pareto frontier. The semi-log model receives 98.1% of the weight. The averaged fit has $R^2 = 0.9508$ and RMSE of 15.5 Elo. Residual ranks for those 12 configurations have Spearman correlation $\rho = 0.9161$ with the full MI ranking. Claude Fable 5.2 (max) leads the observed-only fit at +21.4 Elo, followed by Gemini 4 Neon (xhigh) at +19.2. See the `Observed Sensitivity` and `Imputer Sensitivity` sheets in the [API workbook](outputs/arena_score_vs_cost_ranking.xlsx).

---

## Point-Estimate Pareto Frontier (11 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | **Gemini 4 Neon** | low | $0.41 | 1202.3 | 1229.0 | **-27.4** | [-107.4, +27.5] | 70.6% | Extrap |
| 17 | **GPT-6.1 Sol** | high | $0.65 | 1218.1 | 1263.4 | **-45.7** | [-119.5, +12.8] | 35.9% | Interp |
| 19 | **GPT-6.1 Sol** | xhigh | $0.79 | 1225.8 | 1277.3 | **-51.4** | [-129.5, +10.2] | 24.6% | Interp |
| 11 | **GPT-6.3 Astra** | medium | $0.81 | 1252.7 | 1280.2 | **-28.3** | [-95.2, +27.2] | 46.9% | Extrap |
| 4 | **Gemini 4 Neon** | medium | $0.83 | 1275.4 | 1282.2 | **-7.3** | [-60.9, +36.8] | 73.1% | Extrap |
| 7 | **GPT-6.3 Astra** | high | $1.49 | 1303.3 | 1325.1 | **-21.4** | [-91.0, +35.4] | 31.6% | Extrap |
| 2 | **Claude Fable 5.2** | low | $1.53 | 1359.1 | 1326.4 | **+32.6** | [-18.7, +83.3] | 80.0% | Extrap |
| 1 | **Claude Fable 5.2** | medium | $1.85 | 1373.9 | 1340.1 | **+32.7** | [-18.7, +82.8] | 69.3% | Extrap |
| 3 | **Claude Fable 5.2** | high | $4.11 | 1394.4 | 1400.1 | **-7.0** | [-58.8, +30.0] | 69.9% | Extrap |
| 6 | **Claude Fable 5.2** | xhigh | $6.45 | 1413.0 | 1433.7 | **-20.3** | [-100.9, +14.2] | 71.9% | Extrap |
| 15 | **Claude Fable 5.2** | max | $10.99 | 1433 | 1475.3 | **-42.3** | [-165.3, +11.1] | 74.1% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 32 Active Configurations ≥1192.2 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`, `Imputer Sensitivity`).

<details open>
<summary>All 32 active frontier-class (≥20% win rate / ≥1192.2 Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **Claude Fable 5.2** | medium | $1.85 | 1373.9 | 1340.1 | **+32.7** | [-18.7, +82.8] | 69.3% | Extrap |
| 2 | **Claude Fable 5.2** | low | $1.53 | 1359.1 | 1326.4 | **+32.6** | [-18.7, +83.3] | 80.0% | Extrap |
| 3 | **Claude Fable 5.2** | high | $4.11 | 1394.4 | 1400.1 | **-7.0** | [-58.8, +30.0] | 69.9% | Extrap |
| 4 | **Gemini 4 Neon** | medium | $0.83 | 1275.4 | 1282.2 | **-7.3** | [-60.9, +36.8] | 73.1% | Extrap |
| 5 | **Gemini 4 Neon** | high | $1.55 | 1313.2 | 1328.6 | **-15.1** | [-88.8, +43.6] | 36.1% | Extrap |
| 6 | **Claude Fable 5.2** | xhigh | $6.45 | 1413.0 | 1433.7 | **-20.3** | [-100.9, +14.2] | 71.9% | Extrap |
| 7 | **GPT-6.3 Astra** | high | $1.49 | 1303.3 | 1325.1 | **-21.4** | [-91.0, +35.4] | 31.6% | Extrap |
| 8 | **GPT-6.3 Astra** | xhigh | $2.03 | 1323.8 | 1349.1 | **-22.8** | [-105.8, +35.8] | 16.1% | Extrap |
| 9 | **GPT-6.1 Terra** | xhigh | $0.41 | 1202.1 | 1229.7 | **-27.2** | [-105.7, +24.2] | 65.2% | Interp |
| 10 | **Gemini 4 Neon** | low | $0.41 | 1202.3 | 1229.0 | **-27.4** | [-107.4, +27.5] | 70.6% | Extrap |
| 11 | **GPT-6.3 Astra** | medium | $0.81 | 1252.7 | 1280.2 | **-28.3** | [-95.2, +27.2] | 46.9% | Extrap |
| 12 | **Gemini 4 Neon** | xhigh | $2.55 | 1331 | 1365.5 | **-34.5** | [-112.8, +6.3] | 3.9% | Obs |
| 13 | **GPT-6.1 Sol** | medium | $0.44 | 1197 | 1233.8 | **-36.8** | [-104.2, +4.9] | 40.3% | Obs |
| 14 | **Gemini 4 Carbon** | medium | $1.91 | 1302.4 | 1343.7 | **-40.6** | [-124.8, +25.4] | 10.6% | Extrap |
| 15 | **Claude Fable 5.2** | max | $10.99 | 1433 | 1475.3 | **-42.3** | [-165.3, +11.1] | 74.1% | Obs |
| 16 | **Gemini 4 Carbon** | high | $2.22 | 1310 | 1355.1 | **-45.1** | [-119.6, -4.5] | 0.9% | Obs |
| 17 | **GPT-6.1 Sol** | high | $0.65 | 1218.1 | 1263.4 | **-45.7** | [-119.5, +12.8] | 35.9% | Interp |
| 18 | **Gemini 4 Hydrogen** | high | $0.93 | 1243.2 | 1290.1 | **-47.4** | [-114.9, +13.4] | 22.7% | Extrap |
| 19 | **GPT-6.1 Sol** | xhigh | $0.79 | 1225.8 | 1277.3 | **-51.4** | [-129.5, +10.2] | 24.6% | Interp |
| 20 | **Gemini 4 Carbon** | low | $2.07 | 1293.5 | 1349.4 | **-54.8** | [-140.3, +12.6] | 4.0% | Extrap |
| 21 | **GPT-6.1 Terra** | max | $0.97 | 1236 | 1293.0 | **-57.0** | [-113.9, -19.2] | 5.8% | Obs |
| 22 | **Gemini 4 Hydrogen** | xhigh | $1.51 | 1267 | 1326.1 | **-59.1** | [-119.7, -21.1] | 4.9% | Obs |
| 23 | **GPT-6.3 Astra** | max | $4.25 | 1340 | 1403.8 | **-63.8** | [-157.7, -19.3] | 3.4% | Obs |
| 24 | **GPT-6.1 Sol** | max | $1.18 | 1234 | 1307.7 | **-73.7** | [-129.4, -36.1] | 0.0% | Obs |
| 25 | **Claude Opus 5.5** | xhigh | $4.52 | 1331.7 | 1408.3 | **-76.0** | [-183.6, -6.5] | 5.0% | Interp |
| 26 | **Claude Sonnet 5.5** | high | $1.00 | 1218 | 1295.2 | **-77.2** | [-133.1, -39.4] | 0.0% | Obs |
| 27 | **Claude Opus 5.5** | high | $2.44 | 1281 | 1362.2 | **-81.2** | [-158.5, -40.3] | 0.0% | Obs |
| 28 | **Claude Opus 5.5** | medium | $1.78 | 1256.8 | 1338.3 | **-82.6** | [-163.2, -17.9] | 1.7% | Extrap |
| 29 | **Claude Opus 5.5** | max | $7.91 | 1361 | 1450.5 | **-89.5** | [-197.8, -39.8] | 1.9% | Obs |
| 30 | **Claude Sonnet 5.5** | xhigh | $2.18 | 1254.8 | 1353.9 | **-98.5** | [-177.3, -37.0] | 0.2% | Interp |
| 31 | **Claude Sonnet 5.5** | max | $4.69 | 1277 | 1411.2 | **-134.2** | [-233.0, -88.9] | 0.0% | Obs |
| 32 | **GPT-6.3 Astra** | persistent | $11.72 | 1339.4 | 1479.8 | **-139.8** | [-280.9, -62.4] | 0.5% | Extrap |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
