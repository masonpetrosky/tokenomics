# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **94 model/effort configurations** (31 unique models: 37 observed on Arena + 57 imputed from Artificial Analysis benchmarks), using **Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, toggle Observed-only / ±1 SE (score + cost) error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, Gemini, and Meta Muse in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Rubin MI Akaike Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

To avoid letting legacy or overpriced laggards distort the benchmark curve — while also avoiding the missing-not-at-random (MNAR) bias of excluding unbenchmarked mid-effort tiers — frontier curves are fitted to the **Pareto frontier** across **$M = 1{,}000$ correlated Rubin Multiple Imputation draws** of `(Arena Score, Arena Cost)`. In each draw, three strictly increasing, strictly concave diminishing-returns families (`Semi-Log`, `Generalized Box-Cox Power Law`, and `Shifted Log`) are combined via **small-sample $\text{AIC}_c$ Akaike weights** (preserving strict monotonicity and concavity everywhere while eliminating brittle curve flips when $\Delta\text{AIC}_c < 2$).

Across the $M = 1{,}000$ API draws (averaging **14.6 Pareto configs** per draw, **16** on full-precision point estimates; mean frontier $\text{RMSE} = 29.7$ Elo), mean Akaike weights are **Semi-Log `38.2%`**, **Shifted Log `31.7%`**, and **Box-Cox Power Law `30.1%`** (point-estimate weights: `Shifted Log 49.1%`, `Power Law 29.1%`, `Semi-Log 21.9%`, $R^2 = 0.9347$).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **Only 6 Configurations Sit Above the Rubin MI Frontier Curve:** `Claude Fable 5.2 (low)` (`+43.8 ± 22.5`, 95% CI `[-1.1, +85.0]`, `P(Pareto) = 83.3%` at `$1.71`), `Claude Fable 5.2 (medium)` (`+42.5 ± 21.9`, 95% CI `[+1.4, +88.2]`, `P(Pareto) = 76.1%` at `$2.06`), `Muse Ember 1.1 (max)` (`+37.3 ± 6.6`, 95% CI `[+23.0, +49.1]`, `P(Pareto) = 97.8%` at `$0.0300`), `Muse Ember (max)` (`+21.4 ± 5.6`, 95% CI `[+11.0, +31.7]`, `P(Pareto) = 78.5%` at `$0.0200`), `Claude Fable 5.2 (high)` (`+16.3 ± 19.4`, `P(Pareto) = 91.9%` at `$4.54`), and `Muse Ember (xhigh)` (`+15.9 ± 19.1`, `P(Pareto) = 80.9%` at `$0.0174`, unmasked by removing pre-fit `$0.01` rounding).
- **Uncertainty Separates Proven vs. Extrapolated Leaders:** `Claude Fable 5.2 (low/medium)` lead on expected Elo (`+43.8` / `+42.5`), but carry wide extrapolation uncertainty (`±22` Elo SD) because `Fable 5.2` has only a single observed Arena anchor (`max`). By contrast, observed `Muse Ember 1.1 (max)` (`+37.3 ± 6.6`, 95% CI `[+23.0, +49.1]`, `97.8%` Pareto) and `Muse Ember (max)` (`+21.4 ± 5.6`, `[+11.0, +31.7]`) have the tightest high-confidence positive value signals in the dataset.
- **Mid-Effort Sweet Spots Beat `max` Almost Everywhere:** Pushing from `low`/`medium`/`high` to `max` multiplies cost faster than it adds Elo. `Claude Fable 5.2 (low)` (`+43.8`) and `medium` (`+42.5`) outpace `high` (`+16.3`), `xhigh` (`-18.9`), and `max` (`-45.2` despite holding the highest raw score of `1433`); similarly, `Gemini 4 Neon (medium)` (`-8.0`, `P(Pareto) = 87.0%`) beats `low` (`-23.0`), `high` (`-25.1`), and `xhigh` (`-50.5`).
- **Observed-Only Leaders:** Filtering strictly to observed rows, the top configs on the full MI frontier are `Muse Ember 1.1 (max)` (`+37.3`), `Muse Ember (max)` (`+21.4`), `GPT-6.1 Terra (medium)` (`-27.2`, `P(Pareto) = 89.7%`), `GPT-6 Luna (low)` (`-29.6`, `P(Pareto) = 99.1%`), and `GPT-6 Luna (medium)` (`-29.7`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **Google** sits closest on average (`-61.8`, median `-50.5`), followed by **Muse** (`-86.0`, median `-66.1`, spanning `Muse Ember 1.1` at `+37.3` to `Muse Wonder` at `-226.9`), **OpenAI** (`-86.1`, median `-94.1`), **Anthropic** (`-87.2`, wide spread from `Fable 5.2 (low)` at `+43.8` to legacy `Opus 5` at `-249.6`), **Other** (`-97.9`, median `-90.1`), and **DeepSeek** (`-101.5`). Furthest behind sit **GLM** (`-200.8`) and **xAI** (`-239.9`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (Full Float Precision)
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 94 model/effort configurations (37 observed on Arena, 57 with Artificial Analysis `AA Score` and `AA Cost` only). Full floating-point precision is retained throughout imputation, Pareto filtering, frontier fitting, and subscription scaling so 2-decimal rounding never creates artificial jumps on ultra-cheap configurations.

- **Arena Score Imputation (Pure Within-Model Fixed Effects):** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using the **pure within-model Fixed Effects slope** ($\hat{\beta}_W = 5.5664 \pm 0.7066$ Elo/AA, $\text{df} = 5$, residual SD $\hat{\sigma}_y = 14.31$ Elo). Pure FE eliminates between-model confounding without double-counting the sample (exact Joint REML across all 5 multi-anchor models confirms negligible random-slope heterogeneity, $\hat{\tau}_{\text{slope}} \approx 0$, Cochran's $Q = 4.86$, $p = 0.30$; provider interaction $p = 0.30$). Validated via leave-one-out CV on all 11 multi-anchor observed rows (`RMSE = 20.09` Elo, `MAE = 14.77` Elo).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9100 \pm 0.0624$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1587$) estimated by **iterated inverse-variance Weighted Least Squares (WLS)** across all $n = 36$ uncensored observed rows (excluding only left-censored `$0.01` floor rows). Each row is weighted by $1 / (\hat{\sigma}_{\text{cost}}^2 + \sigma_{\text{round},i}^2)$, where $\sigma_{\text{round},i} = (\$0.005 / \sqrt{3}) / \text{Arena Cost}_i$ propagates 2-decimal dollar rounding into log-cost variance.
- **Calibrated Predictive SEs (Score & Cost):** For interpolation between flanking anchors with fraction $f$, exact predictive SE is $\hat{\sigma}\sqrt{1 + (1-f)^2 + f^2}$; for extrapolation from an observed anchor by $\Delta$, exact predictive SE is $\sqrt{2\hat{\sigma}^2 + (\text{SE}(\hat{\beta})\Delta)^2}$ (giving `~20.3–21.7` Elo on score extrapolations, closely matching empirical LOO-CV RMSE of `20.09` Elo).

### 2. Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

Because Arena predominantly benchmarks `max`/`xhigh` effort tiers, excluding imputed rows introduces severe MNAR bias (putting practically unused `max` configs like `Claude Opus 5.5 (max)` at `$8.08` onto the frontier). Conversely, computing a single Pareto frontier on single-imputation point estimates exposes the `max` operator to winner's-curse spikes.

To get both a realistic mid-effort frontier and honest uncertainty, [`analyze.py`](analyze.py) runs **$M = 1{,}000$ correlated Rubin Multiple Imputation draws**: observed rows stay fixed at their observed values, while imputed `(Score, Cost)` pairs share the draw's global slope parameters ($\beta_W^{(m)}, \beta_{\text{cost}}^{(m)}$) and anchor-level residuals across effort tiers of the same model, plus independent per-config deviations. In every draw, [`frontier.py`](frontier.py) fits all three strictly increasing, strictly concave families via exact 1D-profiled global OLS and combines them using Gaussian small-sample **$\text{AIC}_c$ Akaike weights** ($k = k_{\text{reg}} + 1$ including $\sigma^2$, Burnham & Anderson 2002):

| Candidate Model (Point-Estimate Pareto Frontier, $n = 16$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Shifted Log ($1271.7 + 80.4\ln(C + 0.067)$)** | **3** | **Yes** | **0.9359** | **0.9260** | **30.45** | **24.95** | **120.9** | **49.1%** | **43.63** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9330 | 0.9227 | 31.13 | 27.02 | 121.7 | — | 45.22 |
| **Box-Cox Power Law ($777.9 + 498.0 \cdot C^{0.133}$)** | **3** | **Yes** | **0.9315** | **0.9210** | **31.46** | **27.53** | **122.0** | **29.1%** | **47.36** |
| **Semi-Log ($1286.1 + 56.8\ln C$)** | **2** | **Yes** | **0.9110** | **0.9046** | **35.88** | **32.24** | **122.6** | **21.9%** | **40.26** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.4855 | 0.4487 | 86.25 | 69.40 | 150.6 | — | — |

- **Why Akaike Model Averaging Wins Here:** All three monotone-concave families sit within $\Delta\text{AIC}_c \le 1.6$ (a statistical tie per Burnham & Anderson, with Semi-Log leading on LOO-CV while Shifted Log leads on in-sample $\text{AIC}_c$). Convex Akaike weighting (`Semi-Log 38.2%`, `Shifted Log 31.7%`, `Box-Cox 30.1%` averaged over $M = 1{,}000$ MI draws) preserves strict monotonicity and concavity everywhere (`Box-Cox` bounded to $p \in [-0.5, 0.25]$ and `Shifted Log` floor capped at $s \le \max(0.5\,\text{median}(C), 10\min(C))$ to prevent tail blowups) and removes brittle curve flips across updates.

### 3. Observed-Only Sensitivity, Uncertainty & Prompt-Caching Lens
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **37 observed rows** (12 observed-frontier configs) yields `Power Law 67.3% / Semi-Log 22.3% / Shifted Log 10.4%` ($R^2 = 0.9657$, $\text{RMSE} = 20.5$ Elo) and a **Spearman rank correlation of $\rho = 0.9360$** with the full 94-row Rubin MI residuals (full table in the `Observed Sensitivity` sheet of [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Dual Score + Cost Uncertainty:** Every imputed row carries both `Score_SE` and `Cost_Log_SE` in the workbook, propagated jointly into `SAE_SD`, `95% MI CI`, and `P(Pareto)` (and visualized as 2D `±1 SE` error bars in the [interactive dashboard](https://masonpetrosky.github.io/tokenomics/)).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits. Applying published cache-read discounts (95% on Anthropic/Google/OpenAI, 90% on others) cuts effective API spend by ~45% (`Cached Cost (90% Hit)` column in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Point-Estimate Pareto Frontier (16 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher point-estimate Arena Score (ordered by full-precision cost), shown alongside their $M = 1{,}000$ Rubin MI Elo vs. Frontier, 95% CI, and Pareto probability:

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 13 | **GPT-6 Luna** | low | $0.0100 | 1016 | 1045.6 | **-29.6** | [-51.7, -10.1] | 99.1% | Obs |
| 6 | **Muse Ember** | xhigh | $0.0174 | 1082.9 | 1067.3 | **+15.9** | [-22.9, +53.4] | 80.9% | Extrap |
| 4 | **Muse Ember** | max | $0.0200 | 1094 | 1072.6 | **+21.4** | [+11.0, +31.7] | 78.5% | Obs |
| 3 | **Muse Ember 1.1** | max | $0.0300 | 1127 | 1089.7 | **+37.3** | [+23.0, +49.1] | 97.8% | Obs |
| 12 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1183.2 | **-27.2** | [-56.0, +3.7] | 89.7% | Obs |
| 8 | **GPT-6.1 Terra** | high | $0.28 | 1186.8 | 1206.9 | **-18.8** | [-71.5, +20.8] | 81.9% | Interp |
| 16 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199.1 | 1232.5 | **-32.9** | [-82.3, +8.4] | 42.6% | Interp |
| 10 | **Gemini 4 Neon** | low | $0.44 | 1209.8 | 1235.2 | **-23.0** | [-72.4, +17.5] | 58.8% | Extrap |
| 25 | **GPT-6.1 Sol** | high | $0.65 | 1215.3 | 1260.1 | **-45.6** | [-102.1, +3.2] | 28.8% | Interp |
| 26 | **GPT-6.1 Sol** | xhigh | $0.77 | 1224.0 | 1271.9 | **-47.9** | [-105.2, +0.6] | 28.2% | Interp |
| 7 | **Gemini 4 Neon** | medium | $0.89 | 1271.0 | 1281.7 | **-8.0** | [-55.5, +32.3] | 87.0% | Extrap |
| 11 | **Gemini 4 Neon** | high | $1.64 | 1298.9 | 1325.1 | **-25.1** | [-81.1, +22.3] | 39.7% | Extrap |
| 1 | **Claude Fable 5.2** | low | $1.71 | 1371.8 | 1328.5 | **+43.8** | [-1.1, +85.0] | 83.3% | Extrap |
| 2 | **Claude Fable 5.2** | medium | $2.06 | 1382.9 | 1340.8 | **+42.5** | [+1.4, +88.2] | 76.1% | Extrap |
| 5 | **Claude Fable 5.2** | high | $4.54 | 1416.3 | 1400.4 | **+16.3** | [-21.7, +52.3] | 91.9% | Extrap |
| 24 | **Claude Fable 5.2** | max | $12.06 | 1433 | 1478.2 | **-45.2** | [-164.8, +3.6] | 67.1% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 94 Configurations)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details>
<summary>Expand full 94-row Rubin MI ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **Claude Fable 5.2** | low | $1.71 | 1371.8 | 1328.5 | **+43.8** | [-1.1, +85.0] | 83.3% | Extrap |
| 2 | **Claude Fable 5.2** | medium | $2.06 | 1382.9 | 1340.8 | **+42.5** | [+1.4, +88.2] | 76.1% | Extrap |
| 3 | **Muse Ember 1.1** | max | $0.0300 | 1127 | 1089.7 | **+37.3** | [+23.0, +49.1] | 97.8% | Obs |
| 4 | **Muse Ember** | max | $0.0200 | 1094 | 1072.6 | **+21.4** | [+11.0, +31.7] | 78.5% | Obs |
| 5 | **Claude Fable 5.2** | high | $4.54 | 1416.3 | 1400.4 | **+16.3** | [-21.7, +52.3] | 91.9% | Extrap |
| 6 | **Muse Ember** | xhigh | $0.0174 | 1082.9 | 1067.3 | **+15.9** | [-22.9, +53.4] | 80.9% | Extrap |
| 7 | **Gemini 4 Neon** | medium | $0.89 | 1271.0 | 1281.7 | **-8.0** | [-55.5, +32.3] | 87.0% | Extrap |
| 8 | **GPT-6.1 Terra** | high | $0.28 | 1186.8 | 1206.9 | **-18.8** | [-71.5, +20.8] | 81.9% | Interp |
| 9 | **Claude Fable 5.2** | xhigh | $7.10 | 1416.3 | 1435.7 | **-18.9** | [-107.0, +23.3] | 48.8% | Extrap |
| 10 | **Gemini 4 Neon** | low | $0.44 | 1209.8 | 1235.2 | **-23.0** | [-72.4, +17.5] | 58.8% | Extrap |
| 11 | **Gemini 4 Neon** | high | $1.64 | 1298.9 | 1325.1 | **-25.1** | [-81.1, +22.3] | 39.7% | Extrap |
| 12 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1183.2 | **-27.2** | [-56.0, +3.7] | 89.7% | Obs |
| 13 | **GPT-6 Luna** | low | $0.0100 | 1016 | 1045.6 | **-29.6** | [-51.7, -10.1] | 99.1% | Obs |
| 14 | **GPT-6 Luna** | medium | $0.0300 | 1060 | 1089.7 | **-29.7** | [-44.0, -17.9] | 0.0% | Obs |
| 15 | **GPT-6.1 Terra** | low | $0.0847 | 1105.9 | 1138.3 | **-31.0** | [-84.3, +13.5] | 18.1% | Extrap |
| 16 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199.1 | 1232.5 | **-32.9** | [-82.3, +8.4] | 42.6% | Interp |
| 17 | **Gemini 4 Hydrogen** | high | $0.97 | 1253.3 | 1287.7 | **-34.4** | [-94.9, +14.3] | 44.5% | Extrap |
| 18 | **Gemini 4 Carbon** | high | $2.26 | 1312 | 1347.6 | **-35.6** | [-83.3, -7.1] | 7.1% | Obs |
| 19 | **Gemini 4 Carbon** | medium | $1.95 | 1300.9 | 1337.7 | **-36.8** | [-105.6, +18.8] | 20.1% | Extrap |
| 20 | **Claude Haiku 5.5** | low | $0.0232 | 1039.8 | 1079.1 | **-38.2** | [-88.3, +6.8] | 12.5% | Extrap |
| 21 | **Gemini 4 Hydrogen** | medium | $0.45 | 1197.6 | 1235.9 | **-38.4** | [-94.7, +9.1] | 34.3% | Extrap |
| 22 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1237.4 | **-39.4** | [-69.2, -9.7] | 18.7% | Obs |
| 23 | **GPT-6 Luna** | high | $0.0525 | 1072.0 | 1115.4 | **-43.2** | [-92.0, +2.4] | 0.2% | Interp |
| 24 | **Claude Fable 5.2** | max | $12.06 | 1433 | 1478.2 | **-45.2** | [-164.8, +3.6] | 67.1% | Obs |
| 25 | **GPT-6.1 Sol** | high | $0.65 | 1215.3 | 1260.1 | **-45.6** | [-102.1, +3.2] | 28.8% | Interp |
| 26 | **GPT-6.1 Sol** | xhigh | $0.77 | 1224.0 | 1271.9 | **-47.9** | [-105.2, +0.6] | 28.2% | Interp |
| 27 | **MiniMax-M4** | none given | $0.66 | 1211 | 1261.1 | **-50.1** | [-80.9, -21.1] | 14.5% | Obs |
| 28 | **Gemini 4 Neon** | xhigh | $2.69 | 1310 | 1360.5 | **-50.5** | [-102.5, -21.2] | 0.0% | Obs |
| 29 | **Gemini 4 Hydrogen** | xhigh | $1.56 | 1270 | 1320.7 | **-50.7** | [-88.4, -22.7] | 10.9% | Obs |
| 30 | **GPT-6 Luna** | xhigh | $0.0726 | 1080.0 | 1131.6 | **-51.5** | [-100.4, -5.5] | 0.9% | Interp |
| 31 | **Claude Opus 5.5** | xhigh | $4.57 | 1349.9 | 1401.1 | **-52.5** | [-141.2, +7.3] | 3.8% | Interp |
| 32 | **GPT-6 Luna** | max | $0.11 | 1100 | 1152.6 | **-52.6** | [-79.0, -24.8] | 0.0% | Obs |
| 33 | **GPT-6.1 Terra** | max | $0.99 | 1236 | 1288.7 | **-52.7** | [-83.3, -23.4] | 11.9% | Obs |
| 34 | **GPT-6.1 Sol** | low | $0.22 | 1136.8 | 1191.8 | **-55.3** | [-110.4, -4.9] | 25.6% | Extrap |
| 35 | **Claude Haiku 5.5** | medium | $0.0758 | 1073.2 | 1133.4 | **-58.6** | [-112.0, -6.9] | 0.7% | Extrap |
| 36 | **GPT-6.1 Sol** | max | $1.10 | 1237 | 1296.0 | **-59.0** | [-90.5, -29.9] | 6.0% | Obs |
| 37 | **Gemini 4 Carbon** | low | $2.11 | 1278.6 | 1342.2 | **-65.2** | [-130.5, -7.2] | 5.0% | Extrap |
| 38 | **Claude Opus 5.5** | medium | $1.78 | 1260.7 | 1331.3 | **-70.1** | [-133.7, -10.4] | 6.5% | Extrap |
| 39 | **Claude Opus 5.5** | high | $2.44 | 1283 | 1353.2 | **-70.2** | [-120.5, -41.5] | 0.0% | Obs |
| 40 | **Claude Haiku 5.5** | high | $0.16 | 1101 | 1173.3 | **-72.3** | [-100.8, -42.0] | 0.0% | Obs |
| 41 | **Gemini 4 Hydrogen** | low | $0.22 | 1119.7 | 1192.9 | **-72.4** | [-135.6, -15.1] | 13.3% | Extrap |
| 42 | **Claude Haiku 5.5** | xhigh | $0.27 | 1128.8 | 1203.0 | **-73.2** | [-136.1, -11.4] | 7.9% | Extrap |
| 43 | **Gemini 4 Argon** | high | $1.23 | 1230 | 1303.8 | **-73.8** | [-108.2, -45.2] | 0.0% | Obs |
| 44 | **MiMo-V2.6-Pro** | none given | $0.18 | 1104 | 1180.0 | **-76.0** | [-104.9, -45.1] | 0.0% | Obs |
| 45 | **DeepSeek V4.1 Flash 1017** | max | $0.18 | 1098 | 1180.0 | **-82.0** | [-110.9, -51.1] | 0.0% | Obs |
| 46 | **Claude Opus 5.5** | low | $0.77 | 1188.4 | 1272.8 | **-84.0** | [-140.6, -25.0] | 3.2% | Extrap |
| 47 | **Claude Opus 5.5** | max | $8.08 | 1361 | 1445.5 | **-84.5** | [-185.0, -43.2] | 0.0% | Obs |
| 48 | **DeepSeek V4.1 Flash 1017** | high | $0.14 | 1081.3 | 1166.6 | **-85.3** | [-137.5, -29.1] | 1.1% | Extrap |
| 49 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 1111.5 | 1199.6 | **-86.9** | [-137.8, -34.7] | 2.4% | Extrap |
| 50 | **Claude Sonnet 5.5** | high | $1.07 | 1206 | 1294.1 | **-88.1** | [-118.9, -58.8] | 0.0% | Obs |
| 51 | **Claude Sonnet 5.5** | xhigh | $2.34 | 1257.4 | 1350.3 | **-92.9** | [-160.2, -38.1] | 0.7% | Interp |
| 52 | **GPT-6.2 Sol** | medium | $0.52 | 1151.2 | 1245.2 | **-94.1** | [-156.0, -33.8] | 1.6% | Extrap |
| 53 | **Claude Haiku 5.5** | max | $0.46 | 1140.0 | 1235.8 | **-95.0** | [-158.4, -29.3] | 2.4% | Extrap |
| 54 | **GPT-6.2 Sol** | high | $0.68 | 1167.9 | 1263.9 | **-96.1** | [-158.6, -41.0] | 1.0% | Extrap |
| 55 | **Claude Sonnet 5.5** | medium | $0.54 | 1150.3 | 1248.4 | **-97.3** | [-155.6, -39.4] | 0.9% | Extrap |
| 56 | **GPT-6.2 Sol** | xhigh | $0.78 | 1173.4 | 1272.8 | **-99.6** | [-161.8, -42.2] | 1.2% | Extrap |
| 57 | **Claude Sonnet 5.5** | low | $0.37 | 1122.5 | 1223.8 | **-101.1** | [-160.1, -39.4] | 1.4% | Extrap |
| 58 | **GPT-6 Luna** | non-reasoning | $0.0514 | 1010.4 | 1113.8 | **-104.0** | [-155.4, -56.9] | 0.0% | Extrap |
| 59 | **Inkling 2 Small** | none given | $0.27 | 1100 | 1204.1 | **-104.1** | [-133.2, -73.4] | 0.0% | Obs |
| 60 | **Gemini 4 Argon** | medium | $1.48 | 1213.3 | 1318.2 | **-104.3** | [-171.2, -47.8] | 0.6% | Extrap |
| 61 | **GPT-6.2 Sol** | low | $0.24 | 1089.9 | 1199.0 | **-109.3** | [-167.3, -52.1] | 0.4% | Extrap |
| 62 | **GPT-6.2 Sol** | max | $1.17 | 1179 | 1300.3 | **-121.3** | [-154.2, -92.6] | 0.0% | Obs |
| 63 | **Claude Sonnet 5.5** | max | $5.03 | 1286 | 1408.1 | **-122.1** | [-198.6, -87.8] | 0.0% | Obs |
| 64 | **GPT-6.2 Astra** | high | $2.14 | 1220.9 | 1344.7 | **-122.8** | [-191.5, -64.9] | 0.0% | Extrap |
| 65 | **GPT-6.2 Astra** | medium | $1.71 | 1204.2 | 1328.2 | **-123.4** | [-188.4, -64.7] | 0.2% | Extrap |
| 66 | **GPT-6.2 Astra** | xhigh | $2.55 | 1232.0 | 1358.1 | **-124.9** | [-191.3, -60.4] | 0.0% | Extrap |
| 67 | **GPT-6.2 Astra** | low | $0.75 | 1142.9 | 1271.3 | **-127.3** | [-185.8, -67.5] | 0.0% | Extrap |
| 68 | **GPT-6 Astra** | high | $3.77 | 1258.9 | 1386.9 | **-128.7** | [-219.0, -65.6] | 0.0% | Extrap |
| 69 | **GPT-6 Astra** | medium | $3.22 | 1242.2 | 1374.3 | **-132.7** | [-217.9, -71.8] | 0.0% | Extrap |
| 70 | **GPT-6 Astra** | xhigh | $4.21 | 1258.9 | 1394.5 | **-136.0** | [-223.8, -69.5] | 0.0% | Extrap |
| 71 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.13 | 1025.6 | 1163.1 | **-137.2** | [-191.6, -80.4] | 0.0% | Extrap |
| 72 | **GPT-6 Astra** | low | $1.78 | 1192.1 | 1330.8 | **-138.9** | [-201.3, -80.7] | 0.0% | Extrap |
| 73 | **Muse Spark 1.3** | max | $0.66 | 1113 | 1261.1 | **-148.1** | [-178.9, -119.1] | 0.0% | Obs |
| 74 | **Gemini 3.8 Flash** | medium | $0.76 | 1118.4 | 1271.2 | **-152.9** | [-209.8, -94.2] | 0.0% | Extrap |
| 75 | **Gemini 3.8 Flash** | high | $0.87 | 1124 | 1279.8 | **-155.8** | [-186.3, -127.0] | 0.0% | Obs |
| 76 | **GPT-6.2 Astra** | max | $3.89 | 1232 | 1388.3 | **-156.3** | [-222.6, -124.8] | 0.0% | Obs |
| 77 | **GPT-6 Sol** | max | $2.03 | 1181 | 1339.7 | **-158.7** | [-203.5, -130.6] | 0.0% | Obs |
| 78 | **Amazon Ergo** | none given | $0.31 | 1051 | 1212.5 | **-161.5** | [-191.1, -130.8] | 0.0% | Obs |
| 79 | **Claude Fable 5.1** | high | $6.14 | 1261.9 | 1423.9 | **-161.8** | [-268.2, -93.2] | 0.0% | Extrap |
| 80 | **GPT-6 Astra** | max | $6.84 | 1270 | 1432.2 | **-162.2** | [-253.0, -124.1] | 0.0% | Obs |
| 81 | **Claude Fable 5.1** | medium | $4.66 | 1239.6 | 1402.9 | **-162.9** | [-255.8, -100.8] | 0.0% | Extrap |
| 82 | **Claude Fable 5.1** | low | $3.82 | 1217.3 | 1387.0 | **-169.3** | [-250.2, -104.7] | 0.0% | Extrap |
| 83 | **Claude Fable 5.1** | xhigh | $8.56 | 1278.6 | 1450.5 | **-170.4** | [-289.9, -99.6] | 0.0% | Extrap |
| 84 | **GLM-5.4** | max | $0.99 | 1101 | 1288.7 | **-187.7** | [-218.3, -158.4] | 0.0% | Obs |
| 85 | **Claude Fable 5.1** | max | $10.08 | 1273 | 1463.5 | **-190.5** | [-299.7, -145.4] | 0.0% | Obs |
| 86 | **GLM-5.3** | low | $0.48 | 1043.9 | 1240.9 | **-197.3** | [-253.2, -141.3] | 0.0% | Extrap |
| 87 | **Muse Wonder** | high | $1.29 | 1091.3 | 1308.0 | **-215.4** | [-274.3, -159.0] | 0.0% | Extrap |
| 88 | **Grok 4.7** | low | $1.47 | 1098.7 | 1316.7 | **-217.2** | [-276.6, -159.7] | 0.0% | Extrap |
| 89 | **GLM-5.3** | max | $1.37 | 1094 | 1311.4 | **-217.4** | [-253.7, -189.0] | 0.0% | Obs |
| 90 | **Muse Wonder** | max | $1.90 | 1108 | 1334.9 | **-226.9** | [-270.5, -198.8] | 0.0% | Obs |
| 91 | **Grok 4.6** | xhigh | $2.03 | 1102 | 1339.7 | **-237.7** | [-282.5, -209.6] | 0.0% | Obs |
| 92 | **Grok 4.7** | high | $2.90 | 1121.0 | 1365.8 | **-244.1** | [-318.4, -181.9] | 0.0% | Extrap |
| 93 | **Claude Opus 5** | max | $7.05 | 1185 | 1434.6 | **-249.6** | [-341.8, -210.9] | 0.0% | Obs |
| 94 | **Grok 4.7** | xhigh | $3.57 | 1121 | 1381.7 | **-260.7** | [-324.3, -230.1] | 0.0% | Obs |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_all.py   # Runs API MI analysis, Subscription MI analysis, and rebuilds docs/index.html
```

### Repository Structure

```text
.
├── run_all.py                                          # One-command pipeline for all analyses & dashboard
├── frontier.py                                         # Vectorized monotone-concave AICc Akaike frontier averaging
├── analyze.py                                          # Within-model FE/WLS imputation, Rubin MI (M=1,000) & sensitivity
├── analyze_subscriptions.py                            # Per-model subscription subsidies & $20/$100/$200 MI tiers
├── build_dashboard.py                                  # Generates self-contained docs/index.html (MI parity + live AICc)
├── data/
│   ├── Artificial Analysis vs. Arena Score and Cost.xlsx
│   └── subscription_subsidies.xlsx                     # Measured per-model subsidy multipliers ($20/$100/$200)
├── docs/
│   └── index.html                                      # Live interactive GitHub Pages dashboard
├── outputs/
│   ├── arena_score_vs_cost_ranking.xlsx                # 94-row API MI workbook (4 sheets)
│   ├── arena_score_vs_cost_ranking.png                 # API-cost Rubin MI two-panel figure
│   ├── subscription_model_ranking.xlsx                 # 80-row subscription MI workbook (5 sheets)
│   ├── subscription_score_vs_cost_ranking.png          # $100/mo subscription Rubin MI two-panel figure
│   └── subscription_tier_comparison.png                # $20 vs. $100 vs. $200 tier comparison chart (±1 MI SD)
├── requirements.txt
├── LICENSE
├── README.md                                           # API-cost tokenomics report
└── SUBSCRIPTIONS.md                                    # Per-model subscription tokenomics report
```
