# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **100 model/effort configurations** (32 unique models: 38 observed on Arena + 62 imputed from Artificial Analysis benchmarks), using **Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, toggle Observed-only / ±1 SE (score + cost) error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, Gemini, and Meta Muse in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Rubin MI Akaike Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

To avoid letting legacy or overpriced laggards distort the benchmark curve — while also avoiding the missing-not-at-random (MNAR) bias of excluding unbenchmarked mid-effort tiers — frontier curves are fitted to the **Pareto frontier** across **$M = 1{,}000$ correlated Rubin Multiple Imputation draws** of `(Arena Score, Arena Cost)`. In each draw, three strictly increasing, strictly concave diminishing-returns families (`Semi-Log`, `Generalized Box-Cox Power Law`, and `Shifted Log`) are combined via **small-sample $\text{AIC}_c$ Akaike weights** (preserving strict monotonicity and concavity everywhere while eliminating brittle curve flips when $\Delta\text{AIC}_c < 2$).

Across the $M = 1{,}000$ API draws (averaging **13.1 Pareto configs** per draw, **14** on full-precision point estimates; mean frontier $\text{RMSE} = 34.6$ Elo), mean Akaike weights are **Semi-Log `69.0%`**, **Box-Cox Power Law `16.2%`**, and **Shifted Log `14.9%`** (point-estimate weights: `Semi-Log 77.3%`, `Saturating Power 12.4%`, `Shifted Log 10.2%`, $R^2 = 0.9500$).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **9 Configurations Sit Above the Rubin MI Frontier Curve, Led by `GPT-6.3 Astra`:** Newly added `GPT-6.3 Astra` sweeps the top three spots — `medium` (`+40.7 ± 22.4`, 95% CI `[-2.6, +83.9]`, `P(Pareto) = 99.1%` at `$0.78`), `low` (`+24.8 ± 23.3`, `P(Pareto) = 98.9%` at `$0.33`), and `high` (`+22.7 ± 24.6`, `P(Pareto) = 64.7%` at `$1.41`), plus `xhigh` at `#9` (`+7.6 ± 27.0`). Rounding out the positive frontier group are `Muse Ember 1.1 (max)` (`+22.6 ± 10.3`, 95% CI `[+2.2, +40.7]`, `97.1%` Pareto at `$0.0300`), `Claude Fable 5.2 (low)` (`+19.6 ± 23.2` at `$1.56`), `Muse Ember (max)` (`+18.6 ± 8.4`, `[+1.6, +33.1]` at `$0.0200`), `Claude Fable 5.2 (medium)` (`+17.7 ± 22.4` at `$1.88`), and `Muse Ember (xhigh)` (`+15.7 ± 21.3` at `$0.0174`).
- **Uncertainty Separates Proven vs. Extrapolated Leaders:** `GPT-6.3 Astra (medium/low/high)` and `Claude Fable 5.2 (low/medium)` lead on expected Elo, but carry wide extrapolation uncertainty (`±22–25` Elo SD) because each has only a single observed Arena anchor (`max`). By contrast, observed `Muse Ember 1.1 (max)` (`+22.6 ± 10.3`, 95% CI `[+2.2, +40.7]`, `97.1%` Pareto) and `Muse Ember (max)` (`+18.6 ± 8.4`, `[+1.6, +33.1]`) are the only configurations whose entire 95% MI confidence intervals sit strictly above the frontier.
- **Mid-Effort Sweet Spots Beat `max` and `persistent` Everywhere:** Pushing to `max` or `persistent` multiplies cost far faster than it adds Elo. `GPT-6.3 Astra (medium)` (`+40.7` at `$0.78`) beats `low` (`+24.8`), `high` (`+22.7`), `xhigh` (`+7.6`), `max` (`-31.9` at `$4.00`), and `persistent` (`-105.3` at `$10.94`). Similarly, `Claude Fable 5.2 (low)` (`+19.6`) and `medium` (`+17.7`) outpace `high` (`-4.0`), `xhigh` (`-33.0`), and `max` (`-55.3` despite holding the highest raw score of `1431`).
- **Observed-Only Leaders:** Filtering strictly to observed rows, the top configs on the full MI frontier are `Muse Ember 1.1 (max)` (`+22.6`), `Muse Ember (max)` (`+18.6`), `GPT-6 Luna (low)` (`-19.4`, `P(Pareto) = 99.9%`), `GPT-6.3 Astra (max)` (`-31.9` at `$4.00`, score `1385`), and `GPT-6 Luna (medium)` (`-37.4`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **Google** sits closest on average (`-91.3`, median `-71.6`), followed closely by **OpenAI** (`-96.1`, median `-97.1`, lifted by `GPT-6.3 Astra` at `+40.7`), **Muse** (`-101.6`, median `-82.3`, spanning `Muse Ember 1.1` at `+22.6` to `Muse Wonder` at `-247.2`), **Anthropic** (`-107.3`, spanning `Fable 5.2 (low)` at `+19.6` to legacy `Opus 5` at `-255.0`), **DeepSeek** (`-125.3`), and **Other** (`-126.1`). Furthest behind sit **GLM** (`-225.7`) and **xAI** (`-267.3`).

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs (Full Float Precision)
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 100 model/effort configurations (38 observed on Arena, 62 with Artificial Analysis `AA Score` and `AA Cost` only). Full floating-point precision is retained throughout imputation, Pareto filtering, frontier fitting, and subscription scaling so 2-decimal rounding never creates artificial jumps on ultra-cheap configurations.

- **Arena Score Imputation (Pure Within-Model Fixed Effects):** Linearly interpolated by `AA Score` when flanked by two observed tiers of the same model; otherwise extrapolated from the nearest same-model anchor using the **pure within-model Fixed Effects slope** ($\hat{\beta}_W = 5.3584 \pm 0.7391$ Elo/AA, $\text{df} = 5$, residual SD $\hat{\sigma}_y = 14.97$ Elo). Pure FE eliminates between-model confounding without double-counting the sample. Validated via leave-one-out CV on all 11 multi-anchor observed rows (`RMSE = 22.00` Elo, `MAE = 18.38` Elo).
- **Arena Cost Imputation (Uncensored Quantization-Weighted WLS):** Log-linearly interpolated between flanking uncensored same-model anchors (`> $0.01`), and extrapolated otherwise via within-model log-log cost elasticity ($\hat{\beta}_{\text{cost}} = 0.9095 \pm 0.0526$, $\text{df} = 4$, $\hat{\sigma}_{\text{cost}} = 0.1368$) estimated by **iterated inverse-variance Weighted Least Squares (WLS)** across all $n = 37$ uncensored observed rows (excluding only left-censored `$0.01` floor rows). Each row is weighted by $1 / (\hat{\sigma}_{\text{cost}}^2 + \sigma_{\text{round},i}^2)$, where $\sigma_{\text{round},i} = (\$0.005 / \sqrt{3}) / \text{Arena Cost}_i$ propagates 2-decimal dollar rounding into log-cost variance.
- **Calibrated Predictive SEs (Score & Cost):** For interpolation between flanking anchors with fraction $f$, exact predictive SE is $\hat{\sigma}\sqrt{1 + (1-f)^2 + f^2}$; for extrapolation from an observed anchor by $\Delta$, exact predictive SE is $\sqrt{2\hat{\sigma}^2 + (\text{SE}(\hat{\beta})\Delta)^2}$ (closely matching empirical LOO-CV RMSE of `22.00` Elo).

### 2. Rubin Multiple Imputation ($M = 1{,}000$) & Akaike-Weighted Frontier Selection

Because Arena predominantly benchmarks `max`/`xhigh` effort tiers, excluding imputed rows introduces severe MNAR bias (putting practically unused `max` configs like `Claude Opus 5.5 (max)` at `$7.93` onto the frontier). Conversely, computing a single Pareto frontier on single-imputation point estimates exposes the `max` operator to winner's-curse spikes.

To get both a realistic mid-effort frontier and honest uncertainty, [`analyze.py`](analyze.py) runs **$M = 1{,}000$ correlated Rubin Multiple Imputation draws**: observed rows stay fixed at their observed values, while imputed `(Score, Cost)` pairs share the draw's global slope parameters ($\beta_W^{(m)}, \beta_{\text{cost}}^{(m)}$) and anchor-level residuals across effort tiers of the same model, plus independent per-config deviations. In every draw, [`frontier.py`](frontier.py) fits all three strictly increasing, strictly concave families via exact 1D-profiled global OLS and combines them using Gaussian small-sample **$\text{AIC}_c$ Akaike weights** ($k = k_{\text{reg}} + 1$ including $\sigma^2$, Burnham & Anderson 2002):

| Candidate Model (Point-Estimate Pareto Frontier, $n = 14$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1319.3 + 62.4\ln C$)** | **2** | **Yes** | **0.9497** | **0.9455** | **31.59** | **27.81** | **105.1** | **77.3%** | **35.85** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9512 | 0.9423 | 31.11 | 26.40 | 108.7 | — | 40.18 |
| **Saturating Power ($2819.5 - 1496.3 \cdot C^{-0.040}$)** | **3** | **Yes** | **0.9511** | **0.9422** | **31.16** | **26.57** | **108.7** | **12.4%** | **40.06** |
| **Shifted Log ($1319.3 + 62.4\ln(C + 0.000)$)** | **3** | **Yes** | **0.9497** | **0.9405** | **31.59** | **27.81** | **109.1** | **10.2%** | **37.81** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.4142 | 0.3654 | 107.79 | 99.63 | 139.4 | — | — |

- **Why Akaike Model Averaging Wins Here:** With `GPT-6.3 Astra` lifting the mid-cost frontier (`$0.33–$1.41`), `Semi-Log` leads decisively on both in-sample $\text{AIC}_c$ (`77.3%` point weight, `69.0%` MI mean) and LOO-CV (`35.85` Elo), while `Box-Cox` (`16.2%` MI mean) and `Shifted Log` (`14.9%` MI mean) smoothly capture curvature uncertainty across MI draws while preserving strict monotonicity and concavity everywhere (`Box-Cox` bounded to $p \in [-0.5, 0.25]$ and `Shifted Log` floor capped at $s \le \max(0.5\,\text{median}(C), 10\min(C))$ to prevent tail blowups).

### 3. Observed-Only Sensitivity, Uncertainty & Prompt-Caching Lens
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **38 observed rows** (12 observed-frontier configs) yields `Power Law 70.8% / Semi-Log 14.7% / Shifted Log 14.5%` ($R^2 = 0.9693$, $\text{RMSE} = 20.7$ Elo) and a **Spearman rank correlation of $\rho = 0.9582$** with the full 100-row Rubin MI residuals (full table in the `Observed Sensitivity` sheet of [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Dual Score + Cost Uncertainty:** Every imputed row carries both `Score_SE` and `Cost_Log_SE` in the workbook, propagated jointly into `SAE_SD`, `95% MI CI`, and `P(Pareto)` (and visualized as 2D `±1 SE` error bars in the [interactive dashboard](https://masonpetrosky.github.io/tokenomics/)).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits. Applying published cache-read discounts (95% on Anthropic/Google/OpenAI, 90% on others) cuts effective API spend by ~45% (`Cached Cost (90% Hit)` column in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Point-Estimate Pareto Frontier (14 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher point-estimate Arena Score (ordered by full-precision cost), shown alongside their $M = 1{,}000$ Rubin MI Elo vs. Frontier, 95% CI, and Pareto probability:

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 11 | **GPT-6 Luna** | low | $0.0100 | 1009 | 1028.4 | **-19.4** | [-38.8, -3.8] | 99.9% | Obs |
| 8 | **Muse Ember** | xhigh | $0.0174 | 1078.3 | 1061.7 | **+15.7** | [-29.7, +54.9] | 82.4% | Extrap |
| 6 | **Muse Ember** | max | $0.0200 | 1089 | 1070.4 | **+18.6** | [+1.6, +33.1] | 75.7% | Obs |
| 4 | **Muse Ember 1.1** | max | $0.0300 | 1118 | 1095.4 | **+22.6** | [+2.2, +40.7] | 97.1% | Obs |
| 22 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1213.0 | **-57.0** | [-86.5, -25.1] | 85.9% | Obs |
| 19 | **GPT-6.1 Terra** | high | $0.28 | 1187.2 | 1239.7 | **-52.5** | [-108.0, -7.7] | 57.0% | Interp |
| 2 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1248.4 | **+24.8** | [-18.1, +71.4] | 98.9% | Extrap |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1306.5 | **+40.7** | [-2.6, +83.9] | 99.1% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1346.5 | **+22.7** | [-25.5, +66.3] | 64.7% | Extrap |
| 5 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1353.6 | **+19.6** | [-26.1, +64.8] | 54.9% | Extrap |
| 7 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1366.0 | **+17.7** | [-29.8, +54.9] | 52.1% | Extrap |
| 13 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1416.9 | **-31.9** | [-89.2, +0.1] | 16.4% | Obs |
| 10 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1419.4 | **-4.0** | [-40.4, +28.5] | 81.8% | Extrap |
| 21 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1486.3 | **-55.3** | [-151.4, -13.1] | 63.3% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 100 Configurations)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details>
<summary>Expand full 100-row Rubin MI ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1306.5 | **+40.7** | [-2.6, +83.9] | 99.1% | Extrap |
| 2 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1248.4 | **+24.8** | [-18.1, +71.4] | 98.9% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1346.5 | **+22.7** | [-25.5, +66.3] | 64.7% | Extrap |
| 4 | **Muse Ember 1.1** | max | $0.0300 | 1118 | 1095.4 | **+22.6** | [+2.2, +40.7] | 97.1% | Obs |
| 5 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1353.6 | **+19.6** | [-26.1, +64.8] | 54.9% | Extrap |
| 6 | **Muse Ember** | max | $0.0200 | 1089 | 1070.4 | **+18.6** | [+1.6, +33.1] | 75.7% | Obs |
| 7 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1366.0 | **+17.7** | [-29.8, +54.9] | 52.1% | Extrap |
| 8 | **Muse Ember** | xhigh | $0.0174 | 1078.3 | 1061.7 | **+15.7** | [-29.7, +54.9] | 82.4% | Extrap |
| 9 | **GPT-6.3 Astra** | xhigh | $1.92 | 1374.3 | 1367.3 | **+7.6** | [-53.0, +53.5] | 36.8% | Extrap |
| 10 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1419.4 | **-4.0** | [-40.4, +28.5] | 81.8% | Extrap |
| 11 | **GPT-6 Luna** | low | $0.0100 | 1009 | 1028.4 | **-19.4** | [-38.8, -3.8] | 99.9% | Obs |
| 12 | **Gemini 4 Neon** | medium | $0.84 | 1280.5 | 1311.9 | **-30.4** | [-87.1, +18.2] | 24.9% | Extrap |
| 13 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1416.9 | **-31.9** | [-89.2, +0.1] | 16.4% | Obs |
| 14 | **Claude Fable 5.2** | xhigh | $6.47 | 1414.9 | 1450.1 | **-33.0** | [-100.4, +5.1] | 50.2% | Extrap |
| 15 | **GPT-6 Luna** | medium | $0.0300 | 1058 | 1095.4 | **-37.4** | [-57.8, -19.3] | 0.0% | Obs |
| 16 | **Claude Haiku 5.5** | low | $0.0218 | 1038.1 | 1075.8 | **-38.2** | [-90.9, +14.6] | 16.5% | Extrap |
| 17 | **Gemini 4 Neon** | low | $0.42 | 1221.5 | 1265.5 | **-43.6** | [-102.8, +11.3] | 17.8% | Extrap |
| 18 | **Gemini 4 Neon** | high | $1.56 | 1307.3 | 1353.0 | **-44.9** | [-107.1, +8.2] | 2.7% | Extrap |
| 19 | **GPT-6.1 Terra** | high | $0.28 | 1187.2 | 1239.7 | **-52.5** | [-108.0, -7.7] | 57.0% | Interp |
| 20 | **GPT-6.1 Terra** | low | $0.0848 | 1107.8 | 1161.8 | **-53.8** | [-114.3, -1.3] | 34.1% | Extrap |
| 21 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1486.3 | **-55.3** | [-151.4, -13.1] | 63.3% | Obs |
| 22 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1213.0 | **-57.0** | [-86.5, -25.1] | 85.9% | Obs |
| 23 | **GPT-6 Luna** | high | $0.0504 | 1069.4 | 1128.2 | **-59.0** | [-105.6, -12.9] | 0.4% | Interp |
| 24 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199.6 | 1266.0 | **-65.8** | [-120.5, -14.3] | 10.9% | Interp |
| 25 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1377.2 | **-68.2** | [-111.9, -39.9] | 0.0% | Obs |
| 26 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1386.6 | **-68.6** | [-114.3, -39.4] | 0.0% | Obs |
| 27 | **Gemini 4 Hydrogen** | high | $0.94 | 1249.9 | 1319.3 | **-68.9** | [-131.9, -9.4] | 4.8% | Extrap |
| 28 | **Gemini 4 Carbon** | medium | $1.92 | 1298.3 | 1367.3 | **-69.2** | [-134.2, -15.2] | 0.3% | Extrap |
| 29 | **GPT-6 Luna** | xhigh | $0.0681 | 1077.0 | 1147.6 | **-70.5** | [-122.7, -21.0] | 1.4% | Interp |
| 30 | **Gemini 4 Hydrogen** | medium | $0.44 | 1196.3 | 1267.9 | **-71.6** | [-130.1, -17.1] | 8.7% | Extrap |
| 31 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1271.3 | **-73.3** | [-105.8, -46.9] | 2.3% | Obs |
| 32 | **Claude Opus 5.5** | xhigh | $4.47 | 1349.9 | 1424.1 | **-73.8** | [-148.3, -16.4] | 1.3% | Interp |
| 33 | **GPT-6 Luna** | max | $0.10 | 1096 | 1171.4 | **-75.4** | [-103.3, -43.1] | 0.0% | Obs |
| 34 | **GPT-6.1 Sol** | high | $0.66 | 1214.9 | 1295.0 | **-80.3** | [-133.2, -28.7] | 2.6% | Interp |
| 35 | **Claude Haiku 5.5** | medium | $0.0711 | 1070.2 | 1149.4 | **-80.5** | [-138.2, -22.2] | 1.2% | Extrap |
| 36 | **GPT-6.1 Sol** | low | $0.22 | 1139.1 | 1222.5 | **-83.0** | [-142.7, -24.9] | 29.6% | Extrap |
| 37 | **GPT-6.1 Sol** | xhigh | $0.80 | 1223.3 | 1307.4 | **-83.7** | [-138.1, -33.1] | 1.4% | Interp |
| 38 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1321.1 | **-84.1** | [-119.5, -59.5] | 0.2% | Obs |
| 39 | **MiniMax-M4** | none given | $0.66 | 1211 | 1295.4 | **-84.4** | [-118.5, -59.5] | 0.1% | Obs |
| 40 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1351.3 | **-85.3** | [-123.6, -58.7] | 0.0% | Obs |
| 41 | **Gemini 4 Carbon** | low | $2.08 | 1276.8 | 1373.1 | **-95.9** | [-164.5, -38.6] | 0.0% | Extrap |
| 42 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1333.1 | **-97.1** | [-133.5, -71.8] | 0.0% | Obs |
| 43 | **Claude Opus 5.5** | medium | $1.74 | 1261.6 | 1360.5 | **-98.5** | [-160.1, -38.8] | 0.1% | Extrap |
| 44 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1381.6 | **-98.6** | [-143.9, -69.9] | 0.0% | Obs |
| 45 | **Gemini 4 Hydrogen** | low | $0.22 | 1121.3 | 1221.5 | **-100.1** | [-165.2, -37.0] | 17.2% | Extrap |
| 46 | **Claude Haiku 5.5** | high | $0.15 | 1097 | 1197.7 | **-100.7** | [-128.9, -67.6] | 0.0% | Obs |
| 47 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1463.8 | **-102.8** | [-183.4, -64.4] | 0.0% | Obs |
| 48 | **MiMo-V2.6-Pro** | none given | $0.17 | 1101 | 1205.8 | **-104.8** | [-133.7, -72.0] | 0.0% | Obs |
| 49 | **GPT-6.3 Astra** | persistent | $10.94 | 1379.6 | 1485.2 | **-105.3** | [-224.5, -36.7] | 2.5% | Extrap |
| 50 | **Claude Haiku 5.5** | xhigh | $0.25 | 1123.8 | 1231.3 | **-108.2** | [-168.7, -45.4] | 5.5% | Extrap |
| 51 | **DeepSeek V4.1 Flash 1017** | max | $0.17 | 1097 | 1205.8 | **-108.8** | [-137.7, -76.0] | 0.0% | Obs |
| 52 | **DeepSeek V4.1 Flash 1017** | high | $0.13 | 1080.9 | 1190.2 | **-109.3** | [-162.3, -48.4] | 3.4% | Extrap |
| 53 | **Gemini 4 Argon** | high | $1.23 | 1227 | 1337.1 | **-110.1** | [-145.5, -84.4] | 0.0% | Obs |
| 54 | **Claude Opus 5.5** | low | $0.76 | 1191.9 | 1305.0 | **-111.8** | [-168.2, -53.9] | 0.1% | Extrap |
| 55 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1323.8 | **-111.8** | [-147.4, -87.1] | 0.0% | Obs |
| 56 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 1113.1 | 1231.5 | **-118.1** | [-179.4, -60.1] | 3.4% | Extrap |
| 57 | **Claude Sonnet 5.5** | medium | $0.51 | 1158.4 | 1279.1 | **-119.4** | [-170.7, -59.8] | 0.5% | Extrap |
| 58 | **Claude Sonnet 5.5** | low | $0.35 | 1131.6 | 1253.6 | **-121.7** | [-177.4, -62.5] | 2.0% | Extrap |
| 59 | **GPT-6 Luna** | non-reasoning | $0.0494 | 1003.6 | 1126.9 | **-123.1** | [-180.3, -70.9] | 0.0% | Extrap |
| 60 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1253.1 | 1377.6 | **-123.8** | [-192.2, -69.8] | 0.0% | Interp |
| 61 | **GPT-6.2 Sol** | medium | $0.52 | 1152.2 | 1278.9 | **-126.2** | [-181.4, -71.8] | 0.1% | Extrap |
| 62 | **GPT-6.2 Sol** | high | $0.68 | 1168.3 | 1298.5 | **-130.3** | [-184.5, -76.7] | 0.0% | Extrap |
| 63 | **Inkling 2 Small** | none given | $0.25 | 1100 | 1231.0 | **-131.0** | [-161.5, -100.4] | 0.0% | Obs |
| 64 | **Claude Haiku 5.5** | max | $0.43 | 1134.5 | 1266.2 | **-131.7** | [-191.9, -65.9] | 1.4% | Extrap |
| 65 | **GPT-6.2 Sol** | xhigh | $0.78 | 1173.6 | 1306.6 | **-133.2** | [-191.7, -77.6] | 0.1% | Extrap |
| 66 | **GPT-6.2 Sol** | low | $0.24 | 1093.3 | 1230.6 | **-136.9** | [-197.1, -79.3] | 1.1% | Extrap |
| 67 | **Gemini 4 Argon** | medium | $1.48 | 1210.9 | 1348.9 | **-138.6** | [-201.7, -78.2] | 0.0% | Extrap |
| 68 | **GPT-6.2 Astra** | medium | $1.58 | 1204.2 | 1354.6 | **-149.8** | [-209.4, -94.0] | 0.0% | Extrap |
| 69 | **GPT-6.2 Astra** | high | $1.98 | 1220.3 | 1370.1 | **-149.9** | [-213.2, -90.3] | 0.0% | Extrap |
| 70 | **GPT-6.2 Astra** | xhigh | $2.36 | 1231.0 | 1381.2 | **-150.4** | [-213.5, -89.3] | 0.0% | Extrap |
| 71 | **GPT-6 Astra** | high | $3.77 | 1259.3 | 1412.8 | **-153.8** | [-224.7, -90.9] | 0.0% | Extrap |
| 72 | **GPT-6.2 Astra** | low | $0.70 | 1145.3 | 1299.9 | **-154.4** | [-210.5, -98.8] | 0.0% | Extrap |
| 73 | **GPT-6.2 Sol** | max | $1.17 | 1179 | 1333.7 | **-154.7** | [-191.1, -129.3] | 0.0% | Obs |
| 74 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1430.9 | **-154.9** | [-217.6, -121.2] | 0.0% | Obs |
| 75 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.13 | 1027.3 | 1186.1 | **-157.9** | [-219.2, -99.4] | 0.0% | Extrap |
| 76 | **GPT-6 Astra** | medium | $3.22 | 1243.2 | 1402.0 | **-158.3** | [-229.1, -98.5] | 0.0% | Extrap |
| 77 | **GPT-6 Astra** | xhigh | $4.21 | 1259.3 | 1420.6 | **-160.4** | [-243.5, -98.3] | 0.0% | Extrap |
| 78 | **GPT-6 Astra** | low | $1.78 | 1195.0 | 1361.8 | **-165.9** | [-228.9, -109.6] | 0.0% | Extrap |
| 79 | **Claude Fable 5.1** | high | $5.57 | 1267.3 | 1440.5 | **-173.4** | [-257.3, -111.3] | 0.0% | Extrap |
| 80 | **Claude Fable 5.1** | medium | $4.22 | 1245.8 | 1421.3 | **-174.9** | [-250.4, -116.6] | 0.0% | Extrap |
| 81 | **GPT-6.2 Astra** | max | $3.60 | 1231 | 1409.8 | **-178.8** | [-234.0, -147.6] | 0.0% | Obs |
| 82 | **Claude Fable 5.1** | xhigh | $7.75 | 1283.4 | 1462.8 | **-178.9** | [-276.1, -115.2] | 0.0% | Extrap |
| 83 | **Muse Spark 1.3** | max | $0.63 | 1112 | 1292.2 | **-180.2** | [-214.5, -155.4] | 0.0% | Obs |
| 84 | **Claude Fable 5.1** | low | $3.46 | 1224.4 | 1407.7 | **-182.0** | [-260.2, -122.9] | 0.0% | Extrap |
| 85 | **GPT-6 Astra** | max | $6.84 | 1270 | 1453.6 | **-183.6** | [-258.4, -146.7] | 0.0% | Obs |
| 86 | **Amazon Ergo** | none given | $0.31 | 1061 | 1245.2 | **-184.2** | [-215.4, -155.1] | 0.0% | Obs |
| 87 | **Gemini 3.8 Flash** | medium | $0.76 | 1119.6 | 1304.5 | **-184.9** | [-245.5, -126.8] | 0.0% | Extrap |
| 88 | **GPT-6 Sol** | max | $2.02 | 1183 | 1370.5 | **-187.5** | [-230.1, -159.6] | 0.0% | Obs |
| 89 | **Gemini 3.8 Flash** | high | $0.87 | 1125 | 1313.8 | **-188.8** | [-223.7, -164.3] | 0.0% | Obs |
| 90 | **Claude Fable 5.1** | max | $9.13 | 1278 | 1473.5 | **-195.5** | [-281.7, -155.6] | 0.0% | Obs |
| 91 | **GLM-5.4** | max | $1.00 | 1107 | 1323.2 | **-216.2** | [-251.7, -191.5] | 0.0% | Obs |
| 92 | **GLM-5.3** | low | $0.45 | 1049.8 | 1269.3 | **-219.1** | [-278.1, -170.1] | 0.0% | Extrap |
| 93 | **Muse Wonder** | high | $1.25 | 1100.9 | 1338.9 | **-238.8** | [-299.0, -180.7] | 0.0% | Extrap |
| 94 | **GLM-5.3** | max | $1.28 | 1098 | 1339.8 | **-241.8** | [-277.3, -215.9] | 0.0% | Obs |
| 95 | **Grok 4.7** | low | $1.41 | 1100.6 | 1346.5 | **-246.3** | [-305.3, -190.5] | 0.0% | Extrap |
| 96 | **Muse Wonder** | max | $1.84 | 1117 | 1364.2 | **-247.2** | [-288.5, -219.9] | 0.0% | Obs |
| 97 | **Claude Opus 5** | max | $6.68 | 1197 | 1452.0 | **-255.0** | [-328.7, -218.4] | 0.0% | Obs |
| 98 | **Grok 4.6** | xhigh | $2.00 | 1103 | 1369.9 | **-266.9** | [-309.1, -238.9] | 0.0% | Obs |
| 99 | **Grok 4.7** | high | $2.79 | 1122.0 | 1392.1 | **-271.3** | [-336.3, -214.3] | 0.0% | Extrap |
| 100 | **Grok 4.7** | xhigh | $3.44 | 1122 | 1406.7 | **-284.7** | [-338.8, -253.8] | 0.0% | Obs |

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
│   ├── arena_score_vs_cost_ranking.xlsx                # 100-row API MI workbook (4 sheets)
│   ├── arena_score_vs_cost_ranking.png                 # API-cost Rubin MI two-panel figure
│   ├── subscription_model_ranking.xlsx                 # 86-row subscription MI workbook (5 sheets)
│   ├── subscription_score_vs_cost_ranking.png          # $100/mo subscription Rubin MI two-panel figure
│   └── subscription_tier_comparison.png                # $20 vs. $100 vs. $200 tier comparison chart (±1 MI SD)
├── requirements.txt
├── LICENSE
├── README.md                                           # API-cost tokenomics report
└── SUBSCRIPTIONS.md                                    # Per-model subscription tokenomics report
```
