# Tokenomics: Arena Score vs. Cost Value Analysis (≥20% Win Rate Cohort)

A reproducible statistical analysis of active frontier-class LLM intelligence-per-dollar across **32 model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold against the current #1 model** ($S \ge S_{\max} - 400\log_{10}(4) \approx S_{\max} - 240.8$, currently **≥1190.2 Elo** vs. `Claude Fable 5.2 (max)` at `1431`) after excluding superseded older generations (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, `GPT-6.2 Astra`; `GPT-6.1 Sol` is retained because it outscores `GPT-6.2 Sol`). The active cohort spans **10 unique models** (13 observed on Arena + 19 imputed via **pure Elo-to-Elo within-model Fixed Effects on AA-Briefcase `Analytical_Quality_Elo`** calibrated on non-micro-model anchors $\ge 1100$ Elo), using **Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, switch between `Analytical Quality Elo` (default MI), `50/50 Blend (AA + AQ)`, and `Full AA Index`, sweep the Effort-Scaling Slope ($\beta$) live, toggle Observed-only / ±1 SE error bars, and drag per-model subscription subsidy sliders.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate): Rubin MI Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

Restricting the frontier analysis dynamically to models with at least a **20% implied Elo win rate against the #1 model** (`≥1190.2` Elo today, automatically sliding upward as the frontier advances) prevents ultra-cheap micro-models (`$0.01–$0.03`, `1000–1120` Elo) from skewing the diminishing-returns slope for daily-driver frontier models. Across the $M = 1{,}000$ Student-$t$ Rubin MI draws (averaging **8.5 Pareto configs** per draw, **10** on full-precision point estimates; mean frontier $\text{RMSE} = 33.3$ Elo, point $\text{RMSE} = 32.4$ Elo), **Semi-Log** ($1286.1 + 72.5\ln C$) carries **`95.1%`** mean MI Akaike weight (`Shifted Log` `2.5%`, `Box-Cox` `2.4%`).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **Two Families Dominate the Top Tier:** `GPT-6.3 Astra` and `Claude Fable 5.2` hold the top **8** overall ranks (and 7 of 10 point-estimate Pareto spots). Five configurations sit well above the Rubin MI frontier curve: `GPT-6.3 Astra (high)` (`+27.6 ± 27.2` at `$1.41`), `GPT-6.3 Astra (xhigh)` (`+24.2 ± 32.7` at `$1.92`), `Claude Fable 5.2 (medium)` (`+22.2 ± 28.5` at `$1.88`), `GPT-6.3 Astra (medium)` (`+21.5 ± 29.0`, `96.2%` Pareto at `$0.78`), and `Claude Fable 5.2 (low)` (`+19.8 ± 29.5` at `$1.56`).
- **Mid-to-High Effort Sweet Spots Beat `max` and `persistent`:** `GPT-6.3 Astra (high/xhigh/medium)` (`+27.6` / `+24.2` / `+21.5`) clearly outpace `max` (`-15.6` at `$4.00`) and `persistent` (`-87.3` at `$10.94`), while `GPT-6.3 Astra (low)` falls just below the ≥20% win-rate cutoff (`1189.5` Elo) due to its sharp drop on non-verifiable analytical quality. Likewise, `Claude Fable 5.2 (medium/low)` (`+22.2` / `+19.8`) beat `high` (`-20.5`), `xhigh` (`-28.4`), and `max` (`-43.6` at `$10.99`).
- **Observed-Only Leaders (≥1190 Elo):** Filtering strictly to observed rows, the top configs on the full MI frontier are `GPT-6.3 Astra (max)` (`-15.6` at `$4.00`, score `1385`), `Claude Fable 5.2 (max)` (`-43.6` at `$10.99`, score `1431`), `GPT-6.1 Sol (medium)` (`-44.3` at `$0.46`), `Gemini 4 Carbon (high)` (`-48.8`), and `Gemini 4 Neon (xhigh)` (`-49.9`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **OpenAI** (`-31.8`, median `-44.3`), **Google** (`-55.7`, median `-51.2`), **Other** (`-57.7`, median `-57.7`), **Anthropic** (`-59.3`, median `-74.0`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (AA-Briefcase Analytical Quality Elo FE → Active ≥20% Win-Rate Cohort)
The source data ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) merged with [`data/aa_briefcase_elo.csv`](data/aa_briefcase_elo.csv)) spans 100 model/effort configurations (38 observed on Arena, 62 imputed). Filtering dynamically to **32 active configurations with ≥20% implied win rate vs. #1** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo; 13 observed, 19 imputed) excludes 15 configurations from superseded older generations (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, and `GPT-6.2 Astra`; `GPT-6.1 Sol` is retained because it outperforms `GPT-6.2 Sol`).

- **Arena Score Imputation (Pure Elo-to-Elo Within-Model Fixed Effects on `Analytical_Quality_Elo`):** Linearly interpolated by `Analytical_Quality_Elo` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using the within-model FE slope calibrated on non-micro-model observed anchors ($\ge 1100$ Elo, excluding the `GPT-6 Luna` micro-model cliff at `1009` Elo / `659` AQ Elo):
  - Slope: $\hat{\beta}_{\text{AQ}} = 0.2971 \pm 0.0557$ Arena Elo per Analytical Quality Elo ($\text{df} = 3$, residual SD $\hat{\sigma}_y = 17.01$ Elo).
  - **Zero-leakage LOO-CV head-to-head ($\ge 1100$ Elo, $n = 8$ multi-anchor rows):** **`Analytical_Quality_Elo`** achieves the **lowest MAE (`20.23` Elo, `RMSE = 26.13` Elo)**—beating `AA Score Only` (`26.70` / `23.76`) and composite `AA-Briefcase Elo` (`31.45` / `25.25`)—while delivering a clean unbounded Elo-to-Elo mapping with **$\rho = 0.9396$ Spearman agreement** against the strictly observed-only Arena frontier (vs. `0.8242` for the 50/50 blend and `0.6099` for AA Score only).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9095 \pm 0.0526$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1368$, $n = 37$ uncensored rows).

### 2. Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In every correlated MI draw, [`analyze.py`](analyze.py) draws the global score and cost scaling slopes from **positive-truncated Student-$t_{\text{df}}$ posteriors** ($\text{df}_{\text{score}} = 3$, $\text{df}_{\text{cost}} = 4$) to honestly reflect small-sample slope uncertainty, then [`frontier.py`](frontier.py) fits three strictly increasing, strictly concave families (`Semi-Log`, `Box-Cox Power Law` with $p \in [0, 0.25]$, and `Shifted Log`) to the cohort Pareto frontier and combines them via Gaussian small-sample **$\text{AIC}_c$ Akaike weights**:

| Candidate Model (Point-Estimate Pareto Frontier, $n = 10$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1286.1 + 72.5\ln C$)** | **2** | **Yes** | **0.8385** | **0.8183** | **32.44** | **29.77** | **79.6** | **90.9%** | **40.28** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9216 | 0.8992 | 22.60 | 20.18 | 78.4 | — | 32.73 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8385** | **0.7923** | **32.44** | **29.77** | **85.6** | **4.5%** | **40.28** |
| **Shifted Log ($1286.1 + 72.5\ln(C + 0.000)$)** | **3** | **Yes** | **0.8385** | **0.7923** | **32.44** | **29.77** | **85.6** | **4.5%** | **40.28** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.5430 | 0.4859 | 54.57 | 50.77 | 90.0 | — | — |

### 3. Observed-Only & Imputer Sensitivity
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **13 observed active-cohort rows** (8 observed-frontier configs) yields `Semi-Log 97.8%` ($R^2 = 0.9737$, $\text{RMSE} = 12.6$ Elo) and a **Spearman rank correlation of $\rho = 0.9396$** with the full 32-row Rubin MI residuals (see `Observed Sensitivity` and `Imputer Sensitivity` sheets in [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).

---

## Point-Estimate Pareto Frontier (10 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 9 | **GPT-6.1 Terra** | xhigh | $0.43 | 1205.7 | 1237.3 | **-31.3** | [-96.7, +15.0] | 84.8% | Interp |
| 18 | **MiniMax-M4** | none given | $0.66 | 1211 | 1268.7 | **-57.7** | [-108.2, -21.2] | 28.4% | Obs |
| 17 | **GPT-6.1 Sol** | high | $0.66 | 1217.3 | 1269.6 | **-52.7** | [-124.0, +1.4] | 36.9% | Interp |
| 4 | **GPT-6.3 Astra** | medium | $0.78 | 1303.6 | 1281.7 | **+21.5** | [-34.8, +75.8] | 96.2% | Extrap |
| 1 | **GPT-6.3 Astra** | high | $1.41 | 1352.0 | 1325.0 | **+27.6** | [-29.6, +80.5] | 72.4% | Extrap |
| 3 | **Claude Fable 5.2** | medium | $1.88 | 1367.1 | 1344.1 | **+22.2** | [-37.5, +74.9] | 50.1% | Extrap |
| 2 | **GPT-6.3 Astra** | xhigh | $1.92 | 1370.1 | 1348.2 | **+24.2** | [-40.0, +74.5] | 57.3% | Extrap |
| 6 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1400.6 | **-15.6** | [-102.6, +15.8] | 41.5% | Obs |
| 8 | **Claude Fable 5.2** | xhigh | $6.47 | 1405.4 | 1434.3 | **-28.4** | [-114.3, +12.3] | 61.0% | Extrap |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1474.6 | **-43.6** | [-175.8, -1.4] | 79.5% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 32 Active Configurations ≥1190.2 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`, `Imputer Sensitivity`).

<details open>
<summary>All 32 active frontier-class (≥20% win rate / ≥1190.2 Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **GPT-6.3 Astra** | high | $1.41 | 1352.0 | 1325.0 | **+27.6** | [-29.6, +80.5] | 72.4% | Extrap |
| 2 | **GPT-6.3 Astra** | xhigh | $1.92 | 1370.1 | 1348.2 | **+24.2** | [-40.0, +74.5] | 57.3% | Extrap |
| 3 | **Claude Fable 5.2** | medium | $1.88 | 1367.1 | 1344.1 | **+22.2** | [-37.5, +74.9] | 50.1% | Extrap |
| 4 | **GPT-6.3 Astra** | medium | $0.78 | 1303.6 | 1281.7 | **+21.5** | [-34.8, +75.8] | 96.2% | Extrap |
| 5 | **Claude Fable 5.2** | low | $1.56 | 1350.5 | 1330.8 | **+19.8** | [-43.0, +73.6] | 52.9% | Extrap |
| 6 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1400.6 | **-15.6** | [-102.6, +15.8] | 41.5% | Obs |
| 7 | **Claude Fable 5.2** | high | $4.14 | 1382.6 | 1401.9 | **-20.5** | [-86.7, +23.7] | 36.3% | Extrap |
| 8 | **Claude Fable 5.2** | xhigh | $6.47 | 1405.4 | 1434.3 | **-28.4** | [-114.3, +12.3] | 61.0% | Extrap |
| 9 | **GPT-6.1 Terra** | xhigh | $0.43 | 1205.7 | 1237.3 | **-31.3** | [-96.7, +15.0] | 84.8% | Interp |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1474.6 | **-43.6** | [-175.8, -1.4] | 79.5% | Obs |
| 11 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1242.3 | **-44.3** | [-101.1, -1.8] | 56.8% | Obs |
| 12 | **Gemini 4 Neon** | high | $1.56 | 1286.5 | 1332.0 | **-45.3** | [-113.3, +14.4] | 8.7% | Extrap |
| 13 | **Gemini 4 Carbon** | medium | $1.92 | 1298.0 | 1346.7 | **-48.1** | [-123.8, +14.8] | 4.5% | Extrap |
| 14 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1357.8 | **-48.8** | [-112.3, -17.4] | 0.4% | Obs |
| 15 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1367.9 | **-49.9** | [-116.0, -19.3] | 0.3% | Obs |
| 16 | **Gemini 4 Neon** | medium | $0.84 | 1235.1 | 1287.1 | **-52.4** | [-117.6, +11.3] | 22.0% | Extrap |
| 17 | **GPT-6.1 Sol** | high | $0.66 | 1217.3 | 1269.6 | **-52.7** | [-124.0, +1.4] | 36.9% | Interp |
| 18 | **MiniMax-M4** | none given | $0.66 | 1211 | 1268.7 | **-57.7** | [-108.2, -21.2] | 28.4% | Obs |
| 19 | **GPT-6.1 Sol** | xhigh | $0.80 | 1224.3 | 1282.3 | **-58.0** | [-126.9, -0.7] | 22.0% | Interp |
| 20 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1296.8 | **-59.8** | [-109.8, -26.1] | 7.7% | Obs |
| 21 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1329.7 | **-63.7** | [-117.7, -31.6] | 2.3% | Obs |
| 22 | **Gemini 4 Hydrogen** | high | $0.94 | 1228.0 | 1294.9 | **-67.4** | [-133.3, -3.9] | 10.4% | Extrap |
| 23 | **Claude Opus 5.5** | xhigh | $4.47 | 1339.4 | 1408.5 | **-68.4** | [-169.9, -1.7] | 1.7% | Interp |
| 24 | **Gemini 4 Carbon** | low | $2.08 | 1281.4 | 1352.2 | **-69.9** | [-148.2, -4.5] | 1.1% | Extrap |
| 25 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1309.9 | **-73.9** | [-125.5, -40.8] | 0.0% | Obs |
| 26 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1362.5 | **-79.5** | [-143.2, -48.7] | 0.0% | Obs |
| 27 | **GPT-6.3 Astra** | persistent | $10.94 | 1386.5 | 1474.4 | **-87.3** | [-236.8, -16.8] | 12.2% | Extrap |
| 28 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1299.8 | **-87.8** | [-138.1, -54.0] | 0.0% | Obs |
| 29 | **Claude Opus 5.5** | medium | $1.74 | 1252.1 | 1339.5 | **-88.4** | [-165.3, -23.6] | 0.4% | Extrap |
| 30 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1450.7 | **-89.7** | [-209.3, -52.0] | 0.0% | Obs |
| 31 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1249.9 | 1358.4 | **-107.9** | [-181.4, -49.2] | 0.1% | Interp |
| 32 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1415.6 | **-139.6** | [-236.4, -107.7] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
