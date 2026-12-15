# Tokenomics: Arena Score vs. Cost Value Analysis (≥20% Win Rate Cohort)

A reproducible statistical analysis of active frontier-class LLM intelligence-per-dollar across **33 model/effort configurations** meeting the dynamic **≥20% implied Elo win-rate threshold against the current #1 model** ($S \ge S_{\max} - 400\log_{10}(4) \approx S_{\max} - 240.8$, currently **≥1190.2 Elo** vs. `Claude Fable 5.2 (max)` at `1431`) after excluding superseded older generations (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, `GPT-6.2 Astra`; `GPT-6.1 Sol` is retained because it outscores `GPT-6.2 Sol`). The active cohort spans **10 unique models** (13 observed on Arena + 20 imputed via a **50/50 composite of full AA Intelligence Index + AA-Briefcase Analytical Quality Elo** calibrated on non-micro-model anchors $\ge 1100$ Elo), using **Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, switch between the `50/50 Blend (AA + Analytical Quality)`, `Full AA Index`, and `Analytical Quality Elo` imputers, sweep the Effort-Scaling Slope ($\beta$) live, toggle Observed-only / ±1 SE error bars, and drag per-model subscription subsidy sliders.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, and Gemini in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost (≥1190 Elo / ≥20% Win Rate): Rubin MI Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

Restricting the frontier analysis dynamically to models with at least a **20% implied Elo win rate against the #1 model** (`≥1190.2` Elo today, automatically sliding upward as the frontier advances) prevents ultra-cheap micro-models (`$0.01–$0.03`, `1000–1120` Elo) from skewing the diminishing-returns slope for daily-driver frontier models. Across the $M = 1{,}000$ Student-$t$ Rubin MI draws (averaging **7.9 Pareto configs** per draw, **8** on full-precision point estimates; mean frontier $\text{RMSE} = 27.6$ Elo, point $\text{RMSE} = 18.6$ Elo), **Semi-Log** ($1319.3 + 52.6\ln C$) carries **`96.3%`** mean MI Akaike weight (`Shifted Log` `1.9%`, `Box-Cox` `1.8%`).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **Two Families Define the Frontier:** `GPT-6.3 Astra` and `Claude Fable 5.2` hold all **8** point-estimate Pareto spots and the top **10** overall ranks. Five configurations sit above the Rubin MI frontier curve: `GPT-6.3 Astra (medium)` (`+19.5 ± 22.3`, `97.6%` Pareto at `$0.78`), `GPT-6.3 Astra (high)` (`+18.5 ± 26.0` at `$1.41`), `Claude Fable 5.2 (medium)` (`+14.1 ± 26.7` at `$1.88`), `Claude Fable 5.2 (low)` (`+12.2 ± 26.8` at `$1.56`), and `GPT-6.3 Astra (xhigh)` (`+12.0 ± 30.5` at `$1.92`).
- **Mid-Effort Sweet Spots Beat `max` and `persistent`:** `GPT-6.3 Astra (medium/high/xhigh)` (`+19.5` / `+18.5` / `+12.0`) clearly outpace `max` (`-22.5` at `$4.00`), `low` (`-22.8` at `$0.33`), and `persistent` (`-88.7` at `$10.94`). Likewise, `Claude Fable 5.2 (medium/low)` (`+14.1` / `+12.2`) beat `high` (`-11.8`), `xhigh` (`-26.9`), and `max` (`-41.3` at `$10.99`).
- **Observed-Only Leaders (≥1190 Elo):** Filtering strictly to observed rows, the top configs on the full MI frontier are `GPT-6.3 Astra (max)` (`-22.5` at `$4.00`, score `1385`), `Claude Fable 5.2 (max)` (`-41.3` at `$10.99`, score `1431`), `Gemini 4 Neon (xhigh)` (`-60.9`), `Gemini 4 Carbon (high)` (`-61.1`), and `GPT-6.1 Sol (medium)` (`-71.1`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **OpenAI** (`-45.5`, median `-66.2`), **Anthropic** (`-64.5`, median `-80.0`), **Google** (`-66.4`, median `-61.7`), **Other** (`-81.2`, median `-81.2`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (50/50 Composite AA + Analytical Quality FE → Active ≥20% Win-Rate Cohort)
The source data ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) merged with [`data/aa_briefcase_elo.csv`](data/aa_briefcase_elo.csv)) spans 100 model/effort configurations (38 observed on Arena, 62 imputed). Filtering dynamically to **33 active configurations with ≥20% implied win rate vs. #1** ($S \ge 1431 - 400\log_{10}(4) = 1190.2$ Elo; 13 observed, 20 imputed) excludes 15 configurations from superseded older generations (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra`, and `GPT-6.2 Astra`; `GPT-6.1 Sol` is retained because it outperforms `GPT-6.2 Sol`).

- **Arena Score Imputation (50/50 Composite Within-Model Fixed Effects):** Combines equal within-model-SD weights of the full **AA Intelligence Index** (`AA Score`, verifiable reasoning) and **AA-Briefcase Analytical Quality Elo** (`Analytical_Quality_Elo`, non-verifiable analytical quality), calibrated on non-micro-model observed anchors ($\ge 1100$ Elo, excluding the `GPT-6 Luna` micro-model cliff at `1009` Elo / `659` AQ Elo):
  - Composite FE slope: $\hat{\beta}_Z = 32.22 \pm 5.98$ Elo/SD ($\text{df} = 3$, residual SD $\hat{\sigma}_y = 16.84$ Elo; effective weights `2.90` Elo/AA pt + `0.149` Elo/AQ Elo).
  - **Zero-leakage LOO-CV head-to-head ($\ge 1100$ Elo, $n = 8$ multi-anchor rows):** **Composite 50/50 AA+AQ (`RMSE = 24.81`, `MAE = 21.77` Elo)** outperforms `Analytical Quality Only` (`26.13` / `20.23`), `AA Score Only` (`26.70` / `23.76`), and composite `AA-Briefcase Elo` (`31.45` / `25.25`), while smoothly breaking flat-AA ties (`Claude Fable 5.2 high` vs. `xhigh`) and capturing steeper non-verifiable low-effort drop-offs (`GPT-6.3 Astra low/medium`).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9095 \pm 0.0526$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1368$, $n = 37$ uncensored rows).

### 2. Student-$t$ Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

In every correlated MI draw, [`analyze.py`](analyze.py) draws the global score and cost scaling slopes from **positive-truncated Student-$t_{\text{df}}$ posteriors** ($\text{df}_{\text{score}} = 3$, $\text{df}_{\text{cost}} = 4$) to honestly reflect small-sample slope uncertainty, then [`frontier.py`](frontier.py) fits three strictly increasing, strictly concave families (`Semi-Log`, `Box-Cox Power Law` with $p \in [0, 0.25]$, and `Shifted Log`) to the cohort Pareto frontier and combines them via Gaussian small-sample **$\text{AIC}_c$ Akaike weights**:

| Candidate Model (Point-Estimate Pareto Frontier, $n = 8$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1319.3 + 52.6\ln C$)** | **2** | **Yes** | **0.9044** | **0.8885** | **18.59** | **16.10** | **58.8** | **98.2%** | **31.48** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9754 | 0.9656 | 9.43 | 8.43 | 57.2 | — | 27.06 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.9044** | **0.8662** | **18.59** | **16.10** | **68.1** | **0.9%** | **31.48** |
| **Shifted Log ($1319.3 + 52.6\ln(C + 0.000)$)** | **3** | **Yes** | **0.9044** | **0.8662** | **18.59** | **16.10** | **68.1** | **0.9%** | **31.48** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.5679 | 0.4959 | 39.52 | 30.30 | 70.8 | — | — |

### 3. Observed-Only & Imputer Sensitivity
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **13 observed active-cohort rows** (8 observed-frontier configs) yields `Semi-Log 97.8%` ($R^2 = 0.9737$, $\text{RMSE} = 12.6$ Elo) and a **Spearman rank correlation of $\rho = 0.8242$** with the full 33-row Rubin MI residuals (up from `0.6099` under AA-Score-only imputation; see `Observed Sensitivity` and `Imputer Sensitivity` sheets in [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).

---

## Point-Estimate Pareto Frontier (8 Non-Dominated Configurations)

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 8 | **GPT-6.3 Astra** | low | $0.33 | 1225.9 | 1248.6 | **-22.8** | [-78.2, +24.2] | 92.6% | Extrap |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1323.8 | 1304.0 | **+19.5** | [-22.7, +63.6] | 97.6% | Extrap |
| 2 | **GPT-6.3 Astra** | high | $1.41 | 1359.7 | 1341.8 | **+18.5** | [-37.2, +66.1] | 71.3% | Extrap |
| 3 | **Claude Fable 5.2** | medium | $1.88 | 1372.8 | 1358.0 | **+14.1** | [-43.8, +62.2] | 48.4% | Extrap |
| 7 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1407.5 | **-22.5** | [-102.4, +10.9] | 31.0% | Obs |
| 6 | **Claude Fable 5.2** | high | $4.14 | 1398.0 | 1408.7 | **-11.8** | [-65.0, +25.1] | 56.3% | Extrap |
| 9 | **Claude Fable 5.2** | xhigh | $6.47 | 1409.5 | 1436.8 | **-26.9** | [-93.9, +7.4] | 56.4% | Extrap |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1472.3 | **-41.3** | [-144.3, -0.9] | 74.0% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 33 Active Configurations ≥1190.2 Elo)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`, `Imputer Sensitivity`).

<details open>
<summary>All 33 active frontier-class (≥20% win rate / ≥1190.2 Elo) configurations</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1323.8 | 1304.0 | **+19.5** | [-22.7, +63.6] | 97.6% | Extrap |
| 2 | **GPT-6.3 Astra** | high | $1.41 | 1359.7 | 1341.8 | **+18.5** | [-37.2, +66.1] | 71.3% | Extrap |
| 3 | **Claude Fable 5.2** | medium | $1.88 | 1372.8 | 1358.0 | **+14.1** | [-43.8, +62.2] | 48.4% | Extrap |
| 4 | **Claude Fable 5.2** | low | $1.56 | 1358.7 | 1346.6 | **+12.2** | [-45.6, +62.9] | 52.3% | Extrap |
| 5 | **GPT-6.3 Astra** | xhigh | $1.92 | 1371.7 | 1362.0 | **+12.0** | [-57.1, +62.5] | 48.8% | Extrap |
| 6 | **Claude Fable 5.2** | high | $4.14 | 1398.0 | 1408.7 | **-11.8** | [-65.0, +25.1] | 56.3% | Extrap |
| 7 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1407.5 | **-22.5** | [-102.4, +10.9] | 31.0% | Obs |
| 8 | **GPT-6.3 Astra** | low | $0.33 | 1225.9 | 1248.6 | **-22.8** | [-78.2, +24.2] | 92.6% | Extrap |
| 9 | **Claude Fable 5.2** | xhigh | $6.47 | 1409.5 | 1436.8 | **-26.9** | [-93.9, +7.4] | 56.4% | Extrap |
| 10 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1472.3 | **-41.3** | [-144.3, -0.9] | 74.0% | Obs |
| 11 | **Gemini 4 Neon** | high | $1.56 | 1296.4 | 1347.5 | **-50.8** | [-125.1, +15.0] | 6.4% | Extrap |
| 12 | **Gemini 4 Neon** | medium | $0.84 | 1256.1 | 1308.4 | **-52.6** | [-117.7, +10.7] | 25.7% | Extrap |
| 13 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1378.9 | **-60.9** | [-125.9, -24.5] | 0.2% | Obs |
| 14 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1370.1 | **-61.1** | [-126.0, -23.1] | 0.1% | Obs |
| 15 | **GPT-6.1 Terra** | xhigh | $0.43 | 1202.7 | 1264.4 | **-61.4** | [-157.5, +10.2] | 39.4% | Interp |
| 16 | **Gemini 4 Carbon** | medium | $1.92 | 1297.7 | 1360.6 | **-62.2** | [-143.2, +4.6] | 2.6% | Extrap |
| 17 | **Claude Opus 5.5** | xhigh | $4.47 | 1344.2 | 1414.6 | **-69.6** | [-160.1, -8.1] | 2.2% | Interp |
| 18 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1269.1 | **-71.1** | [-152.4, -7.0] | 19.1% | Obs |
| 19 | **GPT-6.1 Sol** | high | $0.66 | 1216.2 | 1292.8 | **-76.9** | [-162.7, -4.3] | 21.0% | Interp |
| 20 | **Gemini 4 Hydrogen** | high | $0.94 | 1238.2 | 1315.2 | **-77.3** | [-149.3, -8.6] | 7.6% | Extrap |
| 21 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1345.5 | **-79.5** | [-145.4, -36.5] | 0.6% | Obs |
| 22 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1316.8 | **-79.8** | [-148.7, -29.6] | 3.8% | Obs |
| 23 | **GPT-6.1 Sol** | xhigh | $0.80 | 1223.9 | 1304.0 | **-80.1** | [-162.2, -5.6] | 12.6% | Interp |
| 24 | **MiniMax-M4** | none given | $0.66 | 1211 | 1292.2 | **-81.2** | [-156.9, -24.3] | 11.3% | Obs |
| 25 | **Gemini 4 Carbon** | low | $2.08 | 1277.7 | 1365.3 | **-86.6** | [-159.5, -20.4] | 0.1% | Extrap |
| 26 | **GPT-6.3 Astra** | persistent | $10.94 | 1382.8 | 1472.1 | **-88.7** | [-220.5, -17.1] | 7.8% | Extrap |
| 27 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1451.3 | **-90.3** | [-181.2, -55.0] | 0.0% | Obs |
| 28 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1374.3 | **-91.3** | [-158.5, -54.1] | 0.0% | Obs |
| 29 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1328.2 | **-92.2** | [-156.8, -44.6] | 0.0% | Obs |
| 30 | **Claude Opus 5.5** | medium | $1.74 | 1255.9 | 1354.1 | **-99.2** | [-176.2, -35.6] | 0.1% | Extrap |
| 31 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1319.4 | **-107.4** | [-175.8, -57.6] | 0.0% | Obs |
| 32 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1251.7 | 1370.6 | **-118.3** | [-195.1, -55.3] | 0.0% | Interp |
| 33 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1420.6 | **-144.6** | [-229.1, -113.5] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```
