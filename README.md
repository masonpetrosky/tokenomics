# Tokenomics: Arena Score vs. Cost Value Analysis (≥20% Win Rate Cohort)

A reproducible statistical analysis of active frontier-class LLM intelligence-per-dollar across **32 model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold against the current #1 model** ($S \ge S_{\max} - 400\log_{10}(4) \approx S_{\max} - 240.8$, currently **≥1190.2 Elo** vs. `Claude Fable 5.2 (max)` at `1431`) after excluding superseded older generations (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, `GPT-6.2 Astra`; `GPT-6.1 Sol` is retained because it outscores `GPT-6.2 Sol`). The active cohort spans **10 unique models** (13 observed on Arena + 19 imputed via **pure Elo-to-Elo within-model Fixed Effects on the 50/50 average of AA-Briefcase `Analytical_Quality_Elo` + `Presentation_Elo`** calibrated on non-micro-model anchors $\ge 1100$ Elo), using **Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, switch between `50/50 Briefcase Pairwise Elo` (default MI), `Analytical Quality Elo Only`, `Presentation Elo Only`, and `Full AA Index Only`, sweep the Effort-Scaling Slope ($\beta$) live, toggle Observed-only / ±1 SE error bars, and drag per-model subscription subsidy sliders.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate): Rubin MI Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

Restricting the frontier analysis dynamically to models with at least a **20% implied Elo win rate against the #1 model** (`≥1190.2` Elo today, automatically sliding upward as the frontier advances) prevents ultra-cheap micro-models (`$0.01–$0.03`, `1000–1120` Elo) from skewing the diminishing-returns slope for daily-driver frontier models. Across the $M = 1{,}000$ Student-$t$ Rubin MI draws (averaging **8.8 Pareto configs** per draw, **11** on full-precision point estimates; mean frontier $\text{RMSE} = 32.0$ Elo, point $\text{RMSE} = 29.9$ Elo), **Semi-Log** ($1285.7 + 73.4\ln C$) carries **`94.3%`** mean MI Akaike weight (`Shifted Log` `2.9%`, `Box-Cox` `2.8%`).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **Two Families Define the Top Tier:** `Claude Fable 5.2` and `GPT-6.3 Astra` hold the top **7** overall ranks (and 8 of 11 point-estimate Pareto spots). Five configurations sit well above the Rubin MI frontier curve: `Claude Fable 5.2 (medium)` (`+24.8 ± 26.7` at `$1.88`), `Claude Fable 5.2 (low)` (`+24.3 ± 27.4` at `$1.56`), `GPT-6.3 Astra (high)` (`+22.5 ± 27.3` at `$1.41`), `GPT-6.3 Astra (xhigh)` (`+21.1 ± 33.8` at `$1.92`), and `GPT-6.3 Astra (medium)` (`+14.8 ± 30.1`, `90.2%` Pareto at `$0.78`).
- **Mid-to-High Effort Sweet Spots Beat `max` and `persistent`:** `Claude Fable 5.2 (medium/low)` (`+24.8` / `+24.3`) clearly outpace `high` (`-14.2`), `xhigh` (`-27.2`), and `max` (`-49.1` at `$10.99`). Likewise, `GPT-6.3 Astra (high/xhigh/medium)` (`+22.5` / `+21.1` / `+14.8`) beat `max` (`-18.7` at `$4.00`) and `persistent` (`-94.9` at `$10.94`), while `GPT-6.3 Astra (low)` falls just below the ≥20% win-rate cutoff (`1184.4` Elo).
- **Observed-Only Leaders (≥1190 Elo):** Filtering strictly to observed rows, the top configs on the full MI frontier are `GPT-6.3 Astra (max)` (`-18.7` at `$4.00`, score `1385`), `GPT-6.1 Sol (medium)` (`-42.5` at `$0.46`), `Claude Fable 5.2 (max)` (`-49.1` at `$10.99`, score `1431`), `Gemini 4 Carbon (high)` (`-50.6`), and `Gemini 4 Neon (xhigh)` (`-52.0`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **OpenAI** (`-33.3`, median `-42.5`), **Google** (`-48.2`, median `-51.3`), **Other** (`-56.7`, median `-56.7`), **Anthropic** (`-59.8`, median `-80.2`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (50/50 AA-Briefcase Pairwise Elo FE → Active ≥20% Win-Rate Cohort)
The source data ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) merged with [`data/aa_briefcase_elo.csv`](data/aa_briefcase_elo.csv)) spans 100 model/effort configurations (38 observed on Arena, 62 imputed). Filtering dynamically to **32 active configurations with ≥20% implied win rate vs. #1** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo; 13 observed, 19 imputed) excludes 15 configurations from superseded older generations (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, and `GPT-6.2 Astra`; `GPT-6.1 Sol` is retained because it outperforms `GPT-6.2 Sol`).

- **Arena Score Imputation (Pure Elo-to-Elo Within-Model Fixed Effects on `0.5 * (Analytical_Quality_Elo + Presentation_Elo)`):** Combines AA-Briefcase's two pairwise Elo checks (*substance/analytical quality* + *presentation/clarity*, excluding noisy rubric pass rate), calibrated on non-micro-model observed anchors ($\ge 1100$ Elo, excluding the `GPT-6 Luna` micro-model cliff at `1009` Elo):
  - Slope: $\hat{\beta}_{\text{PW}} = 0.3094 \pm 0.0567$ Arena Elo per Briefcase Pairwise Elo ($\text{df} = 3$, residual SD $\hat{\sigma}_y = 16.65$ Elo—the lowest residual SD of any Briefcase or AA single metric).
  - **Zero-leakage LOO-CV head-to-head ($\ge 1100$ Elo, $n = 8$ multi-anchor rows):** **`50/50 (AQ + Presentation)` (`RMSE = 25.89`, `MAE = 22.66` Elo)** outperforms `Analytical Quality Only` (`26.13` / `20.23`), `Presentation Only` (`26.49` / `25.21`), `AA Score Only` (`26.70` / `23.76`), and `AA-Briefcase Elo (w/ Rubric)` (`31.45` / `25.25`), while achieving **$\rho = 0.9615$ Spearman agreement** with the strictly observed-only Arena frontier.
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9095 \pm 0.0526$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1368$, $n = 37$ uncensored rows).

### 2. Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In every correlated MI draw, [`analyze.py`](analyze.py) draws the global score and cost scaling slopes from **positive-truncated Student-$t_{\text{df}}$ posteriors** ($\text{df}_{\text{score}} = 3$, $\text{df}_{\text{cost}} = 4$) to honestly reflect small-sample slope uncertainty, then [`frontier.py`](frontier.py) fits three strictly increasing, strictly concave families (`Semi-Log`, `Box-Cox Power Law` with $p \in [0, 0.25]$, and `Shifted Log`) to the cohort Pareto frontier and combines them via Gaussian small-sample **$\text{AIC}_c$ Akaike weights**:

| Candidate Model (Point-Estimate Pareto Frontier, $n = 11$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1285.7 + 73.4\ln C$)** | **2** | **Yes** | **0.8586** | **0.8429** | **29.93** | **26.28** | **84.2** | **87.3%** | **36.58** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9351 | 0.9189 | 20.28 | 18.35 | 80.9 | — | 28.95 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8586** | **0.8233** | **29.93** | **26.28** | **89.4** | **6.4%** | **36.58** |
| **Shifted Log ($1285.7 + 73.4\ln(C + 0.000)$)** | **3** | **Yes** | **0.8586** | **0.8233** | **29.93** | **26.28** | **89.4** | **6.4%** | **36.58** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.5592 | 0.5103 | 52.85 | 48.52 | 96.7 | — | — |

### 3. Observed-Only & Imputer Sensitivity
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **13 observed active-cohort rows** (8 observed-frontier configs) yields `Semi-Log 97.8%` ($R^2 = 0.9737$, $\text{RMSE} = 12.6$ Elo) and a **Spearman rank correlation of $\rho = 0.9615$** with the full 32-row Rubin MI residuals (up from `0.6099` under AA Score only and `0.9396` under Analytical Quality only; see `Observed Sensitivity` and `Imputer Sensitivity` sheets in [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).

---

## Point-Estimate Pareto Frontier (11 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | **GPT-6.1 Terra** | xhigh | $0.43 | 1203.5 | 1235.3 | **-31.4** | [-96.1, +14.5] | 83.6% | Interp |
| 20 | **MiniMax-M4** | none given | $0.66 | 1211 | 1267.7 | **-56.7** | [-106.3, -21.2] | 28.5% | Obs |
| 15 | **GPT-6.1 Sol** | high | $0.66 | 1219.6 | 1268.6 | **-49.3** | [-118.8, +4.0] | 38.8% | Interp |
| 5 | **GPT-6.3 Astra** | medium | $0.78 | 1296.4 | 1281.1 | **+14.8** | [-47.3, +70.4] | 90.2% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1347.7 | 1325.7 | **+22.5** | [-35.2, +75.4] | 69.0% | Extrap |
| 2 | **Claude Fable 5.2** | low | $1.56 | 1356.0 | 1331.7 | **+24.3** | [-36.4, +75.3] | 59.7% | Extrap |
| 1 | **Claude Fable 5.2** | medium | $1.88 | 1371.0 | 1345.4 | **+24.8** | [-30.4, +72.9] | 53.7% | Extrap |
| 7 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1403.7 | **-18.7** | [-110.8, +15.5] | 37.8% | Obs |
| 6 | **Claude Fable 5.2** | high | $4.14 | 1391.9 | 1404.9 | **-14.2** | [-76.4, +27.5] | 50.6% | Extrap |
| 9 | **Claude Fable 5.2** | xhigh | $6.47 | 1410.7 | 1438.4 | **-27.2** | [-119.6, +9.4] | 65.2% | Extrap |
| 14 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1480.1 | **-49.1** | [-191.8, -4.6] | 74.8% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 32 Active Configurations ≥1190.2 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`, `Imputer Sensitivity`).

<details open>
<summary>All 32 active frontier-class (≥20% win rate / ≥1190.2 Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **Claude Fable 5.2** | medium | $1.88 | 1371.0 | 1345.4 | **+24.8** | [-30.4, +72.9] | 53.7% | Extrap |
| 2 | **Claude Fable 5.2** | low | $1.56 | 1356.0 | 1331.7 | **+24.3** | [-36.4, +75.3] | 59.7% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1347.7 | 1325.7 | **+22.5** | [-35.2, +75.4] | 69.0% | Extrap |
| 4 | **GPT-6.3 Astra** | xhigh | $1.92 | 1368.6 | 1349.7 | **+21.1** | [-49.3, +72.5] | 53.6% | Extrap |
| 5 | **GPT-6.3 Astra** | medium | $0.78 | 1296.4 | 1281.1 | **+14.8** | [-47.3, +70.4] | 90.2% | Extrap |
| 6 | **Claude Fable 5.2** | high | $4.14 | 1391.9 | 1404.9 | **-14.2** | [-76.4, +27.5] | 50.6% | Extrap |
| 7 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1403.7 | **-18.7** | [-110.8, +15.5] | 37.8% | Obs |
| 8 | **Gemini 4 Neon** | medium | $0.84 | 1261.5 | 1286.8 | **-25.5** | [-87.8, +30.3] | 38.3% | Extrap |
| 9 | **Claude Fable 5.2** | xhigh | $6.47 | 1410.7 | 1438.4 | **-27.2** | [-119.6, +9.4] | 65.2% | Extrap |
| 10 | **GPT-6.1 Terra** | xhigh | $0.43 | 1203.5 | 1235.3 | **-31.4** | [-96.1, +14.5] | 83.6% | Interp |
| 11 | **Gemini 4 Neon** | high | $1.56 | 1299.9 | 1333.1 | **-32.8** | [-103.9, +26.7] | 14.7% | Extrap |
| 12 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1240.5 | **-42.5** | [-99.5, -2.3] | 58.7% | Obs |
| 13 | **Gemini 4 Carbon** | medium | $1.92 | 1301.3 | 1348.2 | **-46.3** | [-125.5, +14.4] | 5.5% | Extrap |
| 14 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1480.1 | **-49.1** | [-191.8, -4.6] | 74.8% | Obs |
| 15 | **GPT-6.1 Sol** | high | $0.66 | 1219.6 | 1268.6 | **-49.3** | [-118.8, +4.0] | 38.8% | Interp |
| 16 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1359.6 | **-50.6** | [-113.3, -18.9] | 0.1% | Obs |
| 17 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1370.0 | **-52.0** | [-121.6, -20.0] | 0.2% | Obs |
| 18 | **Gemini 4 Hydrogen** | high | $0.94 | 1241.9 | 1294.9 | **-53.3** | [-117.7, +7.2] | 14.0% | Extrap |
| 19 | **GPT-6.1 Sol** | xhigh | $0.80 | 1227.6 | 1281.7 | **-54.1** | [-121.2, +2.8] | 22.1% | Interp |
| 20 | **MiniMax-M4** | none given | $0.66 | 1211 | 1267.7 | **-56.7** | [-106.3, -21.2] | 28.5% | Obs |
| 21 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1296.7 | **-59.7** | [-108.7, -28.1] | 4.4% | Obs |
| 22 | **Gemini 4 Carbon** | low | $2.08 | 1292.3 | 1353.8 | **-60.5** | [-138.7, +2.3] | 1.4% | Extrap |
| 23 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1330.6 | **-64.6** | [-117.5, -33.7] | 1.6% | Obs |
| 24 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1310.2 | **-74.2** | [-124.9, -42.8] | 0.0% | Obs |
| 25 | **Claude Opus 5.5** | xhigh | $4.47 | 1332.4 | 1412.0 | **-78.9** | [-185.8, -13.0] | 0.6% | Interp |
| 26 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1364.5 | **-81.5** | [-148.2, -49.7] | 0.0% | Obs |
| 27 | **Claude Opus 5.5** | medium | $1.74 | 1258.4 | 1340.7 | **-83.2** | [-160.6, -19.9] | 1.1% | Extrap |
| 28 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1299.8 | **-87.8** | [-137.3, -56.2] | 0.0% | Obs |
| 29 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1455.4 | **-94.4** | [-220.8, -53.5] | 0.0% | Obs |
| 30 | **GPT-6.3 Astra** | persistent | $10.94 | 1384.4 | 1479.8 | **-94.9** | [-253.2, -18.6] | 8.9% | Extrap |
| 31 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1251.9 | 1360.2 | **-107.7** | [-185.2, -50.9] | 0.0% | Interp |
| 32 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1419.2 | **-143.2** | [-246.4, -107.4] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
