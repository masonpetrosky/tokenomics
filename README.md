# Tokenomics: Arena Score vs. Cost Value Analysis (≥20% Win Rate Cohort)

On **December 15, 2026**, the [Agent Arena Index](https://arena.ai/leaderboard/agent) reported **1,433** for Claude Fable 5.2 (max), the highest score in the dataset. The 20% implied win-rate cutoff is now **1,192.2 Elo**. After excluding superseded generations, **32 configurations across 9 models** qualify. Arena supplies scores and median costs per task for 13 of them. The other 19 are estimates based on the same models at different effort settings.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, switch between `50/50 Briefcase Pairwise Elo` (default MI), `Analytical Quality Elo Only`, `Presentation Elo Only`, and `Full AA Index Only`, sweep the Effort-Scaling Slope ($\beta$) live, toggle Observed-only / ±1 SE error bars, and drag per-model subscription subsidy sliders.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (≥1192.2 Elo / ≥20% Win Rate): Rubin MI Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

**[GPT-6.3 Astra (medium)](https://arena.ai/leaderboard/agent/models/gpt-6.3-astra-medium-vw98) ranks fifth in API value, first among measured configurations.** Arena reports 1,270 Elo at `$0.80` per task, 17.3 points above our previous estimate and one cent cheaper. Medium moves up from 11th and sits on the Pareto frontier. With medium and max measured, we can interpolate both scores and costs for high and xhigh.

- **Estimated value.** Claude Fable 5.2 leads at medium (+36.0 Elo vs. the fitted frontier at `$1.84` per task) and low (+35.3 at `$1.53`). The 0.7-point gap is small relative to the uncertainty in both estimates. Arena measures only max effort for this model.
- **Measured costs.** Astra medium scores 70 points below max at less than one-fifth of its `$4.25` cost. GPT-6.1 Sol (medium) remains the least expensive measured configuration above the cutoff at `$0.44` and 1,197 Elo.
- **Provider averages.** Across qualifying configurations, the mean and median Elo differences from the frontier are −37.2 and −42.8 for Google, −50.7 and −46.9 for OpenAI, and −53.6 and −78.9 for Anthropic.

The point estimates put **11 configurations** on the Pareto frontier. Across 1,000 multiple imputation (MI) draws, the frontier averages **8.7 configurations** and 26.27 Elo root mean squared error (RMSE). The semi-log curve receives 94.7% of the mean Akaike weight, followed by Box-Cox and shifted log at 2.7% each. Percentages are rounded independently.

**MI Elo vs. Frontier** is the average difference between a configuration’s score and the fitted score at its cost across draws. Positive values indicate higher scores than the curve predicts. The tables show the 95% interval across draws and the fraction of draws in which no other configuration offers an equal or better score at a lower cost, `P(Pareto)`.

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (50/50 AA-Briefcase Pairwise Elo FE → Active ≥20% Win-Rate Cohort)
The [source workbook](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) and [AA-Briefcase scores](data/aa_briefcase_elo.csv) cover 100 model and effort combinations. The 39 observed rows use the overall **[Agent Arena Index](https://arena.ai/leaderboard/agent)** and **P50 cost per task** in USD, rounded to whole points and cents as displayed. The [December 15 snapshot](https://arena.ai/leaderboard/agent?stream=top) includes 79 Arena entries. Matching requires the same model version and effort. For example, the DeepSeek V4.1 Flash 1017 row uses the [October 17 version](https://arena.ai/leaderboard/agent/models/deepseek-v4.1-flash-20261017-max-wzul), which is distinct from the December 14 release. The other 61 rows retain blank Arena inputs for imputation.

The threshold is $S \ge 1433 - 400\log_{10}(4) \approx 1192.2$. Fifteen otherwise qualifying configurations belong to superseded models (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra` and `GPT-6.2 Astra`). GPT-6.1 Sol remains eligible because it outscores GPT-6.2 Sol. The 32 active configurations include 13 observed scores, 8 interpolations and 11 extrapolations. `Source` describes the score. For GPT-6.3 Astra (persistent), the Briefcase average falls between medium and max, but the AA cost exceeds both, so only the cost requires extrapolation.

- **Arena scores.** The within-model fixed-effects regression uses the average of `Analytical_Quality_Elo` and `Presentation_Elo`, omitting rubric pass rate. Calibration uses observed scores of at least 1,100 Elo. The slope is $\hat{\beta}_{\text{PW}} = 0.2854 \pm 0.0458$ Arena points per Briefcase point ($\text{df}=4$, residual SD 16.33 Elo).
- **Leave-one-out validation.** Among 10 observations from models with multiple qualifying anchors, analytical quality alone has the lowest RMSE at 23.53 Elo (MAE 19.17). The default 50/50 average scores 24.43 (21.90), presentation alone 26.26 (24.51), the Briefcase score with rubric 28.97 (25.31) and AA Score 30.55 (27.47). The small sample limits how precisely these differences can be estimated.
- **Arena costs.** The model interpolates log costs between uncensored same-model anchors above `$0.01`. For extrapolation, the within-model weighted log-log cost elasticity is $\hat{\beta}_{\text{cost}} = 0.9188 \pm 0.0372$ ($\text{df}=5$, log-cost residual SD 0.1070, 38 uncensored rows). The weights account for rounding to cents.

### 2. Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In each of 1,000 simulations, [`analyze.py`](analyze.py) draws shared score and cost slopes from positive-truncated Student-$t$ distributions with 4 and 5 degrees of freedom, respectively. Observed inputs stay fixed. [`frontier.py`](frontier.py) fits semi-log, Box-Cox power and shifted log curves to the Pareto frontier and combines them using small-sample Gaussian $\text{AIC}_c$ weights. The point-estimate fit has an RMSE of 27.88 Elo. The log-quadratic fit is shown for comparison only. It turns downward above `$15.07` per task, outside the range of the fitted points.

| Candidate Model (Point-Estimate Pareto Frontier, $n = 11$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1283.3 + 74.9\ln C$)** | **2** | **Yes** | **0.8748** | **0.8609** | **27.88** | **21.49** | **82.6** | **87.3%** | **33.96** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9231 | 0.9039 | 21.85 | 17.43 | 82.5 | — | 32.02 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8748** | **0.8435** | **27.88** | **21.49** | **87.9** | **6.4%** | **33.96** |
| **Shifted Log ($1283.3 + 74.9\ln(C + 0.000)$)** | **3** | **Yes** | **0.8748** | **0.8435** | **27.88** | **21.49** | **87.9** | **6.4%** | **33.96** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.6065 | 0.5628 | 49.43 | 43.10 | 95.2 | — | — |

### 3. Observed-Only & Imputer Sensitivity
Refitting the frontier using only the 13 observed configurations puts 7 on the Pareto frontier. Claude Fable 5.2 (max) leads this fit at +23.8 Elo, followed by GPT-6.3 Astra (medium) at +21.1. The semi-log model receives 99.8% of the weight. The averaged fit has $R^2 = 0.9301$ and RMSE of 18.1 Elo. Residual ranks for those 13 configurations have Spearman correlation $\rho = 0.8571$ with the full MI ranking. See the `Observed Sensitivity` and `Imputer Sensitivity` sheets in the [API workbook](outputs/arena_score_vs_cost_ranking.xlsx).

---

## Point-Estimate Pareto Frontier (11 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 9 | **Gemini 4 Neon** | low | $0.41 | 1210.6 | 1231.6 | **-20.5** | [-87.6, +22.3] | 78.0% | Extrap |
| 17 | **GPT-6.1 Sol** | high | $0.65 | 1218.1 | 1265.4 | **-46.9** | [-108.3, +3.6] | 36.7% | Interp |
| 19 | **GPT-6.1 Sol** | xhigh | $0.79 | 1225.8 | 1280.4 | **-54.4** | [-115.5, -1.1] | 18.8% | Interp |
| 5 | **GPT-6.3 Astra** | medium | $0.80 | 1270 | 1281.1 | **-11.1** | [-56.2, +17.5] | 70.1% | Obs |
| 4 | **Gemini 4 Neon** | medium | $0.83 | 1278.9 | 1284.2 | **-6.4** | [-53.9, +33.0] | 74.4% | Extrap |
| 6 | **GPT-6.3 Astra** | high | $1.47 | 1310.6 | 1326.3 | **-15.8** | [-79.4, +35.2] | 40.9% | Interp |
| 2 | **Claude Fable 5.2** | low | $1.53 | 1363.8 | 1329.5 | **+35.3** | [-8.6, +80.3] | 84.0% | Extrap |
| 1 | **Claude Fable 5.2** | medium | $1.84 | 1377.6 | 1342.4 | **+36.0** | [-5.1, +77.0] | 71.4% | Extrap |
| 3 | **Claude Fable 5.2** | high | $4.10 | 1396.9 | 1402.4 | **-4.9** | [-52.9, +29.0] | 72.3% | Extrap |
| 8 | **Claude Fable 5.2** | xhigh | $6.44 | 1414.3 | 1434.7 | **-19.8** | [-90.7, +10.9] | 75.6% | Extrap |
| 14 | **Claude Fable 5.2** | max | $10.99 | 1433 | 1475.0 | **-42.0** | [-155.3, +3.8] | 73.9% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 32 Active Configurations ≥1192.2 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`, `Imputer Sensitivity`).

<details open>
<summary>All 32 active frontier-class (≥20% win rate / ≥1192.2 Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **Claude Fable 5.2** | medium | $1.84 | 1377.6 | 1342.4 | **+36.0** | [-5.1, +77.0] | 71.4% | Extrap |
| 2 | **Claude Fable 5.2** | low | $1.53 | 1363.8 | 1329.5 | **+35.3** | [-8.6, +80.3] | 84.0% | Extrap |
| 3 | **Claude Fable 5.2** | high | $4.10 | 1396.9 | 1402.4 | **-4.9** | [-52.9, +29.0] | 72.3% | Extrap |
| 4 | **Gemini 4 Neon** | medium | $0.83 | 1278.9 | 1284.2 | **-6.4** | [-53.9, +33.0] | 74.4% | Extrap |
| 5 | **GPT-6.3 Astra** | medium | $0.80 | 1270 | 1281.1 | **-11.1** | [-56.2, +17.5] | 70.1% | Obs |
| 6 | **GPT-6.3 Astra** | high | $1.47 | 1310.6 | 1326.3 | **-15.8** | [-79.4, +35.2] | 40.9% | Interp |
| 7 | **Gemini 4 Neon** | high | $1.55 | 1314.3 | 1330.2 | **-15.9** | [-76.4, +34.5] | 36.4% | Extrap |
| 8 | **Claude Fable 5.2** | xhigh | $6.44 | 1414.3 | 1434.7 | **-19.8** | [-90.7, +10.9] | 75.6% | Extrap |
| 9 | **Gemini 4 Neon** | low | $0.41 | 1210.6 | 1231.6 | **-20.5** | [-87.6, +22.3] | 78.0% | Extrap |
| 10 | **GPT-6.3 Astra** | xhigh | $2.02 | 1327.1 | 1349.0 | **-21.6** | [-91.6, +35.8] | 14.3% | Interp |
| 11 | **GPT-6.1 Terra** | xhigh | $0.41 | 1202.1 | 1232.7 | **-28.4** | [-98.4, +15.4] | 63.7% | Interp |
| 12 | **Gemini 4 Neon** | xhigh | $2.55 | 1331 | 1366.9 | **-35.9** | [-96.1, -5.1] | 1.3% | Obs |
| 13 | **GPT-6.1 Sol** | medium | $0.44 | 1197 | 1236.8 | **-39.8** | [-94.8, -5.5] | 31.1% | Obs |
| 14 | **Claude Fable 5.2** | max | $10.99 | 1433 | 1475.0 | **-42.0** | [-155.3, +3.8] | 73.9% | Obs |
| 15 | **Gemini 4 Carbon** | medium | $1.91 | 1302.9 | 1345.4 | **-42.8** | [-110.2, +12.7] | 6.1% | Extrap |
| 16 | **Gemini 4 Carbon** | high | $2.22 | 1310 | 1356.6 | **-46.6** | [-102.2, -16.9] | 0.2% | Obs |
| 17 | **GPT-6.1 Sol** | high | $0.65 | 1218.1 | 1265.4 | **-46.9** | [-108.3, +3.6] | 36.7% | Interp |
| 18 | **Gemini 4 Hydrogen** | high | $0.93 | 1244.7 | 1292.9 | **-47.8** | [-111.8, +6.0] | 14.2% | Extrap |
| 19 | **GPT-6.1 Sol** | xhigh | $0.79 | 1225.8 | 1280.4 | **-54.4** | [-115.5, -1.1] | 18.8% | Interp |
| 20 | **Gemini 4 Carbon** | low | $2.07 | 1294.6 | 1351.9 | **-58.2** | [-126.0, +0.8] | 1.7% | Extrap |
| 21 | **GPT-6.1 Terra** | max | $0.97 | 1236 | 1295.3 | **-59.3** | [-104.6, -31.1] | 0.0% | Obs |
| 22 | **Gemini 4 Hydrogen** | xhigh | $1.51 | 1267 | 1328.1 | **-61.1** | [-106.5, -32.2] | 0.0% | Obs |
| 23 | **GPT-6.3 Astra** | max | $4.25 | 1340 | 1404.7 | **-64.7** | [-143.8, -29.8] | 1.4% | Obs |
| 24 | **GPT-6.1 Sol** | max | $1.18 | 1234 | 1309.8 | **-75.8** | [-120.9, -47.7] | 0.0% | Obs |
| 25 | **Claude Opus 5.5** | xhigh | $4.52 | 1331.7 | 1409.2 | **-78.1** | [-163.4, -15.5] | 2.6% | Interp |
| 26 | **Claude Sonnet 5.5** | high | $1.00 | 1218 | 1297.6 | **-79.6** | [-125.2, -51.4] | 0.0% | Obs |
| 27 | **Claude Opus 5.5** | medium | $1.78 | 1258.3 | 1340.0 | **-81.5** | [-147.1, -21.6] | 1.6% | Extrap |
| 28 | **Claude Opus 5.5** | high | $2.44 | 1281 | 1363.6 | **-82.6** | [-141.1, -52.0] | 0.0% | Obs |
| 29 | **Claude Opus 5.5** | max | $7.91 | 1361 | 1450.7 | **-89.7** | [-192.4, -48.5] | 0.9% | Obs |
| 30 | **Claude Sonnet 5.5** | xhigh | $2.18 | 1254.8 | 1355.5 | **-100.6** | [-167.1, -45.0] | 0.0% | Interp |
| 31 | **Claude Sonnet 5.5** | max | $4.69 | 1277 | 1412.0 | **-135.0** | [-217.5, -98.9] | 0.0% | Obs |
| 32 | **GPT-6.3 Astra** | persistent | $11.74 | 1339.5 | 1480.3 | **-140.4** | [-264.1, -70.5] | 0.2% | Interp |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
