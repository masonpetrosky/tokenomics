# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **100 model/effort configurations** (32 unique models: 38 observed on Arena + 62 imputed from Artificial Analysis benchmarks), using **Rubin Multiple Imputation ($M = 1{,}000$)** and **Akaike-weighted ($\text{AIC}_c$) monotone-concave frontier averaging**.

> **Interactive Explorer:** [**masonpetrosky.github.io/tokenomics**](https://masonpetrosky.github.io/tokenomics/) — inspect Rubin MI 95% CIs and `P(Pareto)`, toggle Observed-only / ±1 SE (score + cost) error bars, test prompt-caching hit rates, and drag per-model subscription subsidy sliders live.
>
> **Consumer Subscription Analysis:** See the companion per-model subscription report for ChatGPT, Claude, Gemini, and Meta Muse in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Rubin MI Akaike Frontier & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

To avoid letting legacy or overpriced laggards distort the benchmark curve — while also avoiding the missing-not-at-random (MNAR) bias of excluding unbenchmarked mid-effort tiers — frontier curves are fitted to the **Pareto frontier** across **$M = 1{,}000$ correlated Rubin Multiple Imputation draws** of `(Arena Score, Arena Cost)`. In each draw, three strictly increasing, strictly concave diminishing-returns families (`Semi-Log`, `Box-Cox Power Law` with $p \in [0, 0.25]$, and `Shifted Log`) are combined via **small-sample $\text{AIC}_c$ Akaike weights** (preserving strict monotonicity and concavity everywhere while eliminating brittle curve flips and left-tail plunge artifacts).

Across the $M = 1{,}000$ API draws (averaging **13.1 Pareto configs** per draw, **14** on full-precision point estimates; mean frontier $\text{RMSE} = 35.0$ Elo), mean Akaike weights are **Semi-Log `72.4%`**, **Shifted Log `15.2%`**, and **Box-Cox Power Law `12.5%`** (point-estimate weights: `Semi-Log 79.1%`, `Box-Cox Power 10.5%`, `Shifted Log 10.5%`, $R^2 = 0.9497$).

Each model's **MI Elo vs. Frontier** ($\overline{\text{Arena Score} - \widehat{\text{Frontier}}}$) averages its Elo residual across all $1{,}000$ draws, dampening single-imputation winner's-curse spikes and producing calibrated **95% MI Confidence Intervals** and **Pareto probabilities (`P(Pareto)`)**.

### Key Patterns & Takeaways

- **9 Configurations Sit Above the Rubin MI Frontier Curve, Led by `GPT-6.3 Astra`:** Newly added `GPT-6.3 Astra` sweeps the top three spots — `medium` (`+41.8 ± 22.5`, 95% CI `[-2.5, +85.5]`, `P(Pareto) = 99.1%` at `$0.78`), `low` (`+26.0 ± 23.5`, `P(Pareto) = 98.9%` at `$0.33`), and `high` (`+23.3 ± 24.7`, `P(Pareto) = 64.7%` at `$1.41`), plus `xhigh` at `#9` (`+8.1 ± 27.1`). Rounding out the positive frontier group are `Muse Ember 1.1 (max)` (`+22.7 ± 9.9`, 95% CI `[+3.1, +40.7]`, `97.1%` Pareto at `$0.0300`), `Claude Fable 5.2 (low)` (`+20.2 ± 23.1` at `$1.56`), `Muse Ember (max)` (`+18.2 ± 8.9`, `[0.0, +33.1]` at `$0.0200`), `Claude Fable 5.2 (medium)` (`+18.1 ± 22.3` at `$1.88`), and `Muse Ember (xhigh)` (`+15.1 ± 21.6` at `$0.0174`).
- **Uncertainty Separates Proven vs. Extrapolated Leaders:** `GPT-6.3 Astra (medium/low/high)` and `Claude Fable 5.2 (low/medium)` lead on expected Elo, but carry wide extrapolation uncertainty (`±22–25` Elo SD) because each has only a single observed Arena anchor (`max`). By contrast, observed `Muse Ember 1.1 (max)` (`+22.7 ± 9.9`, 95% CI `[+3.1, +40.7]`, `97.1%` Pareto) has the tightest high-confidence positive value signal in the dataset.
- **Mid-Effort Sweet Spots Beat `max` and `persistent` Everywhere:** Pushing to `max` or `persistent` multiplies cost far faster than it adds Elo. `GPT-6.3 Astra (medium)` (`+41.8` at `$0.78`) beats `low` (`+26.0`), `high` (`+23.3`), `xhigh` (`+8.1`), `max` (`-32.3` at `$4.00`), and `persistent` (`-106.7` at `$10.94`). Similarly, `Claude Fable 5.2 (low)` (`+20.2`) and `medium` (`+18.1`) outpace `high` (`-4.4`), `xhigh` (`-33.5`), and `max` (`-56.4` despite holding the highest raw score of `1431`).
- **Observed-Only Leaders:** Filtering strictly to observed rows, the top configs on the full MI frontier are `Muse Ember 1.1 (max)` (`+22.7`), `Muse Ember (max)` (`+18.2`), `GPT-6 Luna (low)` (`-20.8`, `P(Pareto) = 99.9%`), `GPT-6.3 Astra (max)` (`-32.3` at `$4.00`, score `1385`), and `GPT-6 Luna (medium)` (`-37.3`).
- **Provider Distance to Frontier (Mean MI Elo vs. Frontier):** **Google** sits closest on average (`-90.6`, median `-70.4`), followed closely by **OpenAI** (`-95.6`, median `-96.4`, lifted by `GPT-6.3 Astra` at `+41.8`), **Muse** (`-101.4`, median `-82.0`, spanning `Muse Ember 1.1` at `+22.7` to `Muse Wonder` at `-246.9`), **Anthropic** (`-107.4`, spanning `Fable 5.2 (low)` at `+20.2` to legacy `Opus 5` at `-256.0`), **DeepSeek** (`-124.2`), and **Other** (`-124.9`). Furthest behind sit **GLM** (`-224.8`) and **xAI** (`-267.1`).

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
| **Semi-Log ($1319.3 + 62.4\ln C$)** | **2** | **Yes** | **0.9497** | **0.9455** | **31.59** | **27.81** | **105.1** | **79.1%** | **35.85** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9512 | 0.9423 | 31.11 | 26.40 | 108.7 | — | 40.18 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.9497** | **0.9405** | **31.59** | **27.81** | **109.1** | **10.5%** | **36.91** |
| **Shifted Log ($1319.3 + 62.4\ln(C + 0.000)$)** | **3** | **Yes** | **0.9497** | **0.9405** | **31.59** | **27.81** | **109.1** | **10.5%** | **37.81** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.4142 | 0.3654 | 107.79 | 99.63 | 139.4 | — | — |

- **Why Akaike Model Averaging with $p \ge 0$ Wins Here:** With `GPT-6.3 Astra` lifting the mid-cost frontier (`$0.33–$1.41`), `Semi-Log` leads decisively on both in-sample $\text{AIC}_c$ (`79.1%` point weight, `72.4%` MI mean) and LOO-CV (`35.85` Elo; `AICc-Avg` `36.12` Elo). Bounding `Box-Cox` to $p \in [0, 0.25]$ (and capping `Shifted Log` floor at $s \le \max(0.5\,\text{median}(C), 10\min(C))$) preserves strict monotonicity and concavity everywhere while preventing negative-power left-tail plunges as $C \to 0$.

### 3. Observed-Only Sensitivity, Uncertainty & Prompt-Caching Lens
- **Observed-Only Validation:** Fitting the identical Akaike-averaged frontier exclusively to the **38 observed rows** (12 observed-frontier configs) yields `Power Law 70.8% / Semi-Log 14.7% / Shifted Log 14.5%` ($R^2 = 0.9693$, $\text{RMSE} = 20.7$ Elo) and a **Spearman rank correlation of $\rho = 0.9582$** with the full 100-row Rubin MI residuals (full table in the `Observed Sensitivity` sheet of [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx)).
- **Dual Score + Cost Uncertainty:** Every imputed row carries both `Score_SE` and `Cost_Log_SE` in the workbook, propagated jointly into `SAE_SD`, `95% MI CI`, and `P(Pareto)` (and visualized as 2D `±1 SE` error bars in the [interactive dashboard](https://masonpetrosky.github.io/tokenomics/)).
- **Prompt-Caching Cost Lens (`Cached Cost (90% Hit)`):** Coding agents (`Claude Code`, `Codex`, `Antigravity`) typically run ~85% input / 15% output tokens with ~90% input cache hits. Applying published cache-read discounts (95% on Anthropic/Google/OpenAI, 90% on others) cuts effective API spend by ~45% (`Cached Cost (90% Hit)` column in the workbook, and adjustable 0–95% hit-rate slider in the dashboard).

---

## Point-Estimate Pareto Frontier (14 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher point-estimate Arena Score (ordered by full-precision cost), shown alongside their $M = 1{,}000$ Rubin MI Elo vs. Frontier, 95% CI, and Pareto probability:

| Overall Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 11 | **GPT-6 Luna** | low | $0.0100 | 1009 | 1029.8 | **-20.8** | [-41.9, -4.8] | 99.9% | Obs |
| 8 | **Muse Ember** | xhigh | $0.0174 | 1078.3 | 1062.3 | **+15.1** | [-30.0, +54.9] | 82.4% | Extrap |
| 6 | **Muse Ember** | max | $0.0200 | 1089 | 1070.8 | **+18.2** | [+0.0, +33.1] | 75.7% | Obs |
| 4 | **Muse Ember 1.1** | max | $0.0300 | 1118 | 1095.3 | **+22.7** | [+3.1, +40.7] | 97.1% | Obs |
| 21 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1211.8 | **-55.8** | [-81.6, -25.1] | 85.9% | Obs |
| 19 | **GPT-6.1 Terra** | high | $0.28 | 1187.2 | 1238.5 | **-51.3** | [-103.3, -7.5] | 57.0% | Interp |
| 2 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1247.2 | **+26.0** | [-15.4, +72.2] | 98.9% | Extrap |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1305.5 | **+41.8** | [-2.5, +85.5] | 99.1% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1345.8 | **+23.3** | [-25.5, +66.3] | 64.7% | Extrap |
| 5 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1353.0 | **+20.2** | [-25.8, +65.5] | 54.9% | Extrap |
| 7 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1365.6 | **+18.1** | [-30.1, +55.4] | 52.1% | Extrap |
| 13 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1417.3 | **-32.3** | [-89.2, +0.1] | 16.4% | Obs |
| 10 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1419.8 | **-4.4** | [-40.6, +28.5] | 81.8% | Extrap |
| 22 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1487.9 | **-56.9** | [-151.4, -14.8] | 63.3% | Obs |

---

## Full Ranking Relative to Rubin MI Frontier (All 100 Configurations)

The complete formatted workbook is available at [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`, `Observed Sensitivity`).

<details>
<summary>Expand full 100-row Rubin MI ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | MI Expected | MI Elo vs. Frontier | 95% MI CI | P(Pareto) | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | **GPT-6.3 Astra** | medium | $0.78 | 1347.5 | 1305.5 | **+41.8** | [-2.5, +85.5] | 99.1% | Extrap |
| 2 | **GPT-6.3 Astra** | low | $0.33 | 1272.5 | 1247.2 | **+26.0** | [-15.4, +72.2] | 98.9% | Extrap |
| 3 | **GPT-6.3 Astra** | high | $1.41 | 1368.9 | 1345.8 | **+23.3** | [-25.5, +66.3] | 64.7% | Extrap |
| 4 | **Muse Ember 1.1** | max | $0.0300 | 1118 | 1095.3 | **+22.7** | [+3.1, +40.7] | 97.1% | Obs |
| 5 | **Claude Fable 5.2** | low | $1.56 | 1372.1 | 1353.0 | **+20.2** | [-25.8, +65.5] | 54.9% | Extrap |
| 6 | **Muse Ember** | max | $0.0200 | 1089 | 1070.8 | **+18.2** | [+0.0, +33.1] | 75.7% | Obs |
| 7 | **Claude Fable 5.2** | medium | $1.88 | 1382.8 | 1365.6 | **+18.1** | [-30.1, +55.4] | 52.1% | Extrap |
| 8 | **Muse Ember** | xhigh | $0.0174 | 1078.3 | 1062.3 | **+15.1** | [-30.0, +54.9] | 82.4% | Extrap |
| 9 | **GPT-6.3 Astra** | xhigh | $1.92 | 1374.3 | 1366.9 | **+8.1** | [-53.0, +54.1] | 36.8% | Extrap |
| 10 | **Claude Fable 5.2** | high | $4.14 | 1414.9 | 1419.8 | **-4.4** | [-40.6, +28.5] | 81.8% | Extrap |
| 11 | **GPT-6 Luna** | low | $0.0100 | 1009 | 1029.8 | **-20.8** | [-41.9, -4.8] | 99.9% | Obs |
| 12 | **Gemini 4 Neon** | medium | $0.84 | 1280.5 | 1311.0 | **-29.5** | [-85.7, +18.5] | 24.9% | Extrap |
| 13 | **GPT-6.3 Astra** | max | $4.00 | 1385 | 1417.3 | **-32.3** | [-89.2, +0.1] | 16.4% | Obs |
| 14 | **Claude Fable 5.2** | xhigh | $6.47 | 1414.9 | 1451.0 | **-34.0** | [-100.7, +4.6] | 50.2% | Extrap |
| 15 | **GPT-6 Luna** | medium | $0.0300 | 1058 | 1095.3 | **-37.3** | [-56.9, -19.3] | 0.0% | Obs |
| 16 | **Claude Haiku 5.5** | low | $0.0218 | 1038.1 | 1076.2 | **-38.6** | [-91.8, +14.0] | 16.5% | Extrap |
| 17 | **Gemini 4 Neon** | low | $0.42 | 1221.5 | 1264.3 | **-42.4** | [-98.2, +11.7] | 17.8% | Extrap |
| 18 | **Gemini 4 Neon** | high | $1.56 | 1307.3 | 1352.5 | **-44.4** | [-105.1, +8.7] | 2.7% | Extrap |
| 19 | **GPT-6.1 Terra** | high | $0.28 | 1187.2 | 1238.5 | **-51.3** | [-103.3, -7.5] | 57.0% | Interp |
| 20 | **GPT-6.1 Terra** | low | $0.0848 | 1107.8 | 1160.9 | **-52.8** | [-110.9, -1.3] | 34.1% | Extrap |
| 21 | **GPT-6.1 Terra** | medium | $0.19 | 1156 | 1211.8 | **-55.8** | [-81.6, -25.1] | 85.9% | Obs |
| 22 | **Claude Fable 5.2** | max | $10.99 | 1431 | 1487.9 | **-56.9** | [-151.4, -14.8] | 63.3% | Obs |
| 23 | **GPT-6 Luna** | high | $0.0504 | 1069.4 | 1127.6 | **-58.4** | [-103.7, -12.9] | 0.4% | Interp |
| 24 | **GPT-6.1 Terra** | xhigh | $0.43 | 1199.6 | 1264.9 | **-64.6** | [-116.5, -13.9] | 10.9% | Interp |
| 25 | **Gemini 4 Carbon** | high | $2.23 | 1309 | 1377.1 | **-68.1** | [-112.0, -39.9] | 0.0% | Obs |
| 26 | **Gemini 4 Hydrogen** | high | $0.94 | 1249.9 | 1318.5 | **-68.1** | [-131.9, -9.4] | 4.8% | Extrap |
| 27 | **Gemini 4 Neon** | xhigh | $2.56 | 1318 | 1386.5 | **-68.5** | [-114.8, -39.4] | 0.0% | Obs |
| 28 | **Gemini 4 Carbon** | medium | $1.92 | 1298.3 | 1367.0 | **-68.9** | [-134.3, -15.2] | 0.3% | Extrap |
| 29 | **GPT-6 Luna** | xhigh | $0.0681 | 1077.0 | 1146.7 | **-69.6** | [-119.7, -20.8] | 1.4% | Interp |
| 30 | **Gemini 4 Hydrogen** | medium | $0.44 | 1196.3 | 1266.8 | **-70.4** | [-126.4, -16.2] | 8.7% | Extrap |
| 31 | **GPT-6.1 Sol** | medium | $0.46 | 1198 | 1270.2 | **-72.2** | [-101.2, -46.9] | 2.3% | Obs |
| 32 | **Claude Opus 5.5** | xhigh | $4.47 | 1349.9 | 1424.6 | **-74.4** | [-148.5, -16.4] | 1.3% | Interp |
| 33 | **GPT-6 Luna** | max | $0.10 | 1096 | 1170.4 | **-74.4** | [-97.3, -43.1] | 0.0% | Obs |
| 34 | **GPT-6.1 Sol** | high | $0.66 | 1214.9 | 1294.0 | **-79.3** | [-129.4, -28.7] | 2.6% | Interp |
| 35 | **Claude Haiku 5.5** | medium | $0.0711 | 1070.2 | 1148.6 | **-79.6** | [-135.5, -22.2] | 1.2% | Extrap |
| 36 | **GPT-6.1 Sol** | low | $0.22 | 1139.1 | 1221.3 | **-81.8** | [-139.5, -24.3] | 29.6% | Extrap |
| 37 | **GPT-6.1 Sol** | xhigh | $0.80 | 1223.3 | 1306.5 | **-82.8** | [-136.5, -33.1] | 1.4% | Interp |
| 38 | **GPT-6.1 Terra** | max | $0.97 | 1237 | 1320.3 | **-83.3** | [-116.7, -59.5] | 0.2% | Obs |
| 39 | **MiniMax-M4** | none given | $0.66 | 1211 | 1294.3 | **-83.3** | [-114.6, -59.5] | 0.1% | Obs |
| 40 | **Gemini 4 Hydrogen** | xhigh | $1.52 | 1266 | 1350.8 | **-84.8** | [-123.5, -58.7] | 0.0% | Obs |
| 41 | **Gemini 4 Carbon** | low | $2.08 | 1276.8 | 1372.9 | **-95.7** | [-164.4, -38.5] | 0.0% | Extrap |
| 42 | **GPT-6.1 Sol** | max | $1.16 | 1236 | 1332.4 | **-96.4** | [-131.0, -71.8] | 0.0% | Obs |
| 43 | **Claude Opus 5.5** | medium | $1.74 | 1261.6 | 1360.1 | **-98.1** | [-160.1, -38.7] | 0.1% | Extrap |
| 44 | **Claude Opus 5.5** | high | $2.38 | 1283 | 1381.5 | **-98.5** | [-144.2, -69.9] | 0.0% | Obs |
| 45 | **Gemini 4 Hydrogen** | low | $0.22 | 1121.3 | 1220.3 | **-98.9** | [-162.8, -36.7] | 17.2% | Extrap |
| 46 | **Claude Haiku 5.5** | high | $0.15 | 1097 | 1196.5 | **-99.5** | [-124.6, -67.6] | 0.0% | Obs |
| 47 | **MiMo-V2.6-Pro** | none given | $0.17 | 1101 | 1204.6 | **-103.6** | [-128.9, -72.0] | 0.0% | Obs |
| 48 | **Claude Opus 5.5** | max | $7.93 | 1361 | 1465.0 | **-104.0** | [-183.4, -64.8] | 0.0% | Obs |
| 49 | **GPT-6.3 Astra** | persistent | $10.94 | 1379.6 | 1486.8 | **-106.9** | [-224.5, -38.1] | 2.5% | Extrap |
| 50 | **Claude Haiku 5.5** | xhigh | $0.25 | 1123.8 | 1230.1 | **-107.0** | [-161.7, -44.7] | 5.5% | Extrap |
| 51 | **DeepSeek V4.1 Flash 1017** | max | $0.17 | 1097 | 1204.6 | **-107.6** | [-132.9, -76.0] | 0.0% | Obs |
| 52 | **DeepSeek V4.1 Flash 1017** | high | $0.13 | 1080.9 | 1189.1 | **-108.1** | [-159.6, -48.3] | 3.4% | Extrap |
| 53 | **Gemini 4 Argon** | high | $1.23 | 1227 | 1336.4 | **-109.4** | [-144.3, -84.4] | 0.0% | Obs |
| 54 | **Claude Opus 5.5** | low | $0.76 | 1191.9 | 1304.1 | **-110.8** | [-167.1, -53.0] | 0.1% | Extrap |
| 55 | **Claude Sonnet 5.5** | high | $1.01 | 1212 | 1323.1 | **-111.1** | [-144.8, -87.1] | 0.0% | Obs |
| 56 | **GPT-6.1 Terra** | non-reasoning | $0.25 | 1113.1 | 1230.3 | **-116.8** | [-174.9, -59.8] | 3.4% | Extrap |
| 57 | **Claude Sonnet 5.5** | medium | $0.51 | 1158.4 | 1278.0 | **-118.4** | [-169.5, -59.4] | 0.5% | Extrap |
| 58 | **Claude Sonnet 5.5** | low | $0.35 | 1131.6 | 1252.4 | **-120.5** | [-174.6, -62.5] | 2.0% | Extrap |
| 59 | **GPT-6 Luna** | non-reasoning | $0.0494 | 1003.6 | 1126.3 | **-122.5** | [-176.2, -70.9] | 0.0% | Extrap |
| 60 | **Claude Sonnet 5.5** | xhigh | $2.24 | 1253.1 | 1377.5 | **-123.7** | [-192.3, -69.8] | 0.0% | Interp |
| 61 | **GPT-6.2 Sol** | medium | $0.52 | 1152.2 | 1277.8 | **-125.1** | [-177.7, -71.7] | 0.1% | Extrap |
| 62 | **GPT-6.2 Sol** | high | $0.68 | 1168.3 | 1297.5 | **-129.3** | [-182.0, -76.7] | 0.0% | Extrap |
| 63 | **Inkling 2 Small** | none given | $0.25 | 1100 | 1229.8 | **-129.8** | [-156.5, -100.4] | 0.0% | Obs |
| 64 | **Claude Haiku 5.5** | max | $0.43 | 1134.5 | 1265.1 | **-130.6** | [-188.2, -65.9] | 1.4% | Extrap |
| 65 | **GPT-6.2 Sol** | xhigh | $0.78 | 1173.6 | 1305.7 | **-132.2** | [-190.3, -77.4] | 0.1% | Extrap |
| 66 | **GPT-6.2 Sol** | low | $0.24 | 1093.3 | 1229.4 | **-135.7** | [-194.3, -78.7] | 1.1% | Extrap |
| 67 | **Gemini 4 Argon** | medium | $1.48 | 1210.9 | 1348.5 | **-138.1** | [-199.7, -78.2] | 0.0% | Extrap |
| 68 | **GPT-6.2 Astra** | medium | $1.58 | 1204.2 | 1354.1 | **-149.3** | [-209.4, -94.0] | 0.0% | Extrap |
| 69 | **GPT-6.2 Astra** | high | $1.98 | 1220.3 | 1369.8 | **-149.6** | [-213.1, -90.3] | 0.0% | Extrap |
| 70 | **GPT-6.2 Astra** | xhigh | $2.36 | 1231.0 | 1381.0 | **-150.3** | [-213.5, -89.2] | 0.0% | Extrap |
| 71 | **GPT-6.2 Astra** | low | $0.70 | 1145.3 | 1298.9 | **-153.4** | [-209.1, -98.8] | 0.0% | Extrap |
| 72 | **GPT-6.2 Sol** | max | $1.17 | 1179 | 1333.0 | **-154.0** | [-188.7, -129.3] | 0.0% | Obs |
| 73 | **GPT-6 Astra** | high | $3.77 | 1259.3 | 1413.1 | **-154.1** | [-224.7, -90.9] | 0.0% | Extrap |
| 74 | **Claude Sonnet 5.5** | max | $4.91 | 1276 | 1431.6 | **-155.6** | [-217.7, -121.3] | 0.0% | Obs |
| 75 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.13 | 1027.3 | 1184.9 | **-156.8** | [-212.7, -99.4] | 0.0% | Extrap |
| 76 | **GPT-6 Astra** | medium | $3.22 | 1243.2 | 1402.2 | **-158.5** | [-229.1, -98.4] | 0.0% | Extrap |
| 77 | **GPT-6 Astra** | xhigh | $4.21 | 1259.3 | 1421.0 | **-160.9** | [-243.5, -98.4] | 0.0% | Extrap |
| 78 | **GPT-6 Astra** | low | $1.78 | 1195.0 | 1361.3 | **-165.4** | [-228.8, -109.4] | 0.0% | Extrap |
| 79 | **Claude Fable 5.1** | high | $5.57 | 1267.3 | 1441.3 | **-174.1** | [-257.3, -111.7] | 0.0% | Extrap |
| 80 | **Claude Fable 5.1** | medium | $4.22 | 1245.8 | 1421.7 | **-175.3** | [-250.9, -116.6] | 0.0% | Extrap |
| 81 | **GPT-6.2 Astra** | max | $3.60 | 1231 | 1410.0 | **-179.0** | [-234.0, -147.6] | 0.0% | Obs |
| 82 | **Muse Spark 1.3** | max | $0.63 | 1112 | 1291.2 | **-179.2** | [-210.2, -155.4] | 0.0% | Obs |
| 83 | **Claude Fable 5.1** | xhigh | $7.75 | 1283.4 | 1464.0 | **-180.0** | [-276.1, -115.2] | 0.0% | Extrap |
| 84 | **Claude Fable 5.1** | low | $3.46 | 1224.4 | 1407.9 | **-182.2** | [-260.2, -122.9] | 0.0% | Extrap |
| 85 | **Amazon Ergo** | none given | $0.31 | 1061 | 1244.0 | **-183.0** | [-210.5, -155.1] | 0.0% | Obs |
| 86 | **Gemini 3.8 Flash** | medium | $0.76 | 1119.6 | 1303.6 | **-184.0** | [-244.2, -126.2] | 0.0% | Extrap |
| 87 | **GPT-6 Astra** | max | $6.84 | 1270 | 1454.7 | **-184.7** | [-258.4, -147.2] | 0.0% | Obs |
| 88 | **GPT-6 Sol** | max | $2.02 | 1183 | 1370.3 | **-187.3** | [-230.1, -159.6] | 0.0% | Obs |
| 89 | **Gemini 3.8 Flash** | high | $0.87 | 1125 | 1313.0 | **-188.0** | [-220.7, -164.3] | 0.0% | Obs |
| 90 | **Claude Fable 5.1** | max | $9.13 | 1278 | 1474.9 | **-196.9** | [-281.7, -156.4] | 0.0% | Obs |
| 91 | **GLM-5.4** | max | $1.00 | 1107 | 1322.4 | **-215.4** | [-248.9, -191.5] | 0.0% | Obs |
| 92 | **GLM-5.3** | low | $0.45 | 1049.8 | 1268.1 | **-217.9** | [-273.0, -168.5] | 0.0% | Extrap |
| 93 | **Muse Wonder** | high | $1.25 | 1100.9 | 1338.3 | **-238.2** | [-298.1, -180.7] | 0.0% | Extrap |
| 94 | **GLM-5.3** | max | $1.28 | 1098 | 1339.1 | **-241.1** | [-277.1, -215.9] | 0.0% | Obs |
| 95 | **Grok 4.7** | low | $1.41 | 1100.6 | 1345.9 | **-245.8** | [-304.5, -190.3] | 0.0% | Extrap |
| 96 | **Muse Wonder** | max | $1.84 | 1117 | 1363.9 | **-246.9** | [-287.8, -219.9] | 0.0% | Obs |
| 97 | **Claude Opus 5** | max | $6.68 | 1197 | 1453.0 | **-256.0** | [-328.7, -218.8] | 0.0% | Obs |
| 98 | **Grok 4.6** | xhigh | $2.00 | 1103 | 1369.6 | **-266.6** | [-309.1, -238.9] | 0.0% | Obs |
| 99 | **Grok 4.7** | high | $2.79 | 1122.0 | 1392.2 | **-271.3** | [-336.7, -214.3] | 0.0% | Extrap |
| 100 | **Grok 4.7** | xhigh | $3.44 | 1122 | 1406.9 | **-284.9** | [-338.8, -253.8] | 0.0% | Obs |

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
