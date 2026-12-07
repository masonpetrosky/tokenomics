# Tokenomics: Arena Score vs. Cost Value Analysis

A reproducible statistical analysis of LLM intelligence-per-dollar across **93 model/effort configurations** (30 unique models: 36 observed on Arena + 57 imputed from Artificial Analysis benchmarks).

> **Looking for consumer subscription pricing?** See the companion analysis for ChatGPT, Claude, and Gemini plans in [**`SUBSCRIPTIONS.md`**](SUBSCRIPTIONS.md).

![Arena Score vs. Cost: Power-Law Expected Curve & Value Residuals](outputs/arena_score_vs_cost_ranking.png)

## Summary

A **Power-Law Diminishing-Returns Model** best captures the relationship between Arena Score and Arena Cost across all 93 configurations:

$$\widehat{\text{Arena Score}} = 883.9 + 301.1 \times (\text{Arena Cost})^{0.1625}$$

Each model's **Score Above Expected** is its vertical residual ($\text{Arena Score} - \widehat{\text{Arena Score}}$), measuring how many Elo points it delivers above or below the market's cost-adjusted expectation.

### Key Patterns & Takeaways

- **Mid-Effort Sweet Spots Beat `max` Almost Everywhere:** Across multi-tier frontier models, pushing from `medium`/`high` to `max` multiplies cost faster than it adds Elo. `Claude Fable 5.2 (medium)` (`+124.9` at `$2.81`) and `low` (`+120.8` at `$2.32`) outperform `max` (`+69.9` at `$17.89`) on value; the same holds for `Gemini 4 Neon` (`medium` `+92.6` vs. `xhigh` `+73.1`), `Claude Opus 5.5` (`xhigh` `+69.7` vs. `max` `+37.4`), `GPT-6.1 Sol` (`medium` `+54.0` vs. `max` `+34.2`), and `GPT-6.2 Astra` (`high` `-9.9` vs. `max` `-37.5`).
- **Observed-Only Leaders:** Filtering strictly to observed rows (no estimation error), the top value leaders are `Gemini 4 Neon (xhigh)` (`+73.1`), `Claude Fable 5.2 (max)` (`+69.9`), `Gemini 4 Carbon (high)` (`+64.3`), `Gemini 4 Hydrogen (xhigh)` (`+56.4`), and `GPT-6.1 Sol (medium)` (`+54.0`), closely followed by ultra-budget standout `Muse Ember (max)` (`+53.6` at `$0.02`).
- **Provider Efficiency Gaps (Mean Score Above Expected):** **Google** leads overall (`+35.2` Elo, median `+56.4`, pulled down only by legacy `Gemini 3.8 Flash`), followed by **Anthropic** (`+9.5`, wide spread from `Fable 5.2` at `+124.9` to legacy `Opus 5` at `-140.4`) and **OpenAI** (`+8.4`, driven by `Sol`/`Terra` while `Astra` tiers sit negative). At the bottom sit **Muse** (`-33.4`, split between `Ember` `+53.6` and `Wonder` `-109.7`), **GLM** (`-90.1`), and **xAI** (`-118.5`).
- **Non-Reasoning Modes Destroy Value:** Every `non-reasoning` tier (`GPT-6.1 Terra`, `GPT-6 Luna`, `DeepSeek V4.1 Flash 1017`) underperforms its own reasoning tiers by 35–68 Elo because it sheds significant intelligence without cutting cost proportionally.

---

## Methodology

### 1. Imputing Missing Arena Scores & Costs
The source workbook ([`data/Artificial Analysis vs. Arena Score and Cost.xlsx`](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx)) contains 93 model/effort configurations, of which 36 have observed Arena Scores and Arena Costs and 57 have Artificial Analysis (`AA Score`, `AA Cost`) measurements only.

- **Arena Score Imputation:** For configurations flanked by two observed tiers of the same model, Arena Score is linearly interpolated by `AA Score`. For configurations outside observed same-model anchors, Arena Score is extrapolated from the nearest same-model anchor using a provider-group slope combining a within-model fixed-effects slope (`5.598` Elo/AA point) and linear mixed-effects slopes shrunk toward the pooled slope (`Anthropic: 7.759`, `Google: 5.994`, `OpenAI: 4.927`, `Other: 5.598`).
- **Arena Cost Imputation:** Log-linearly interpolated between flanking same-model anchors when available, and extrapolated otherwise using the within-model log-log cost elasticity ($\beta_{\text{cost}} = 0.9521$, estimated on observed anchors $\ge \$0.04$).

### 2. Model Selection & Fit Diagnostics
Testing candidate functional forms across all 93 configurations (cost spanning 1,789× from `$0.01` to `$17.89`):

| Candidate Model | Params ($k$) | $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | AIC | 10-Fold CV RMSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Power Law ($a + b \cdot C^{0.163}$)** | **3** | **0.6200** | **0.6116** | **57.96** | **46.20** | **761.1** | **59.98** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) | 3 | 0.6200 | 0.6116 | 57.96 | 46.16 | 761.1 | 59.86 |
| Shifted Log ($a + b\ln(C + 0.069)$) | 3 | 0.6189 | 0.6105 | 58.04 | 45.98 | 761.4 | — |
| Semi-Log ($a + b\ln C$) | 2 | 0.6043 | 0.6000 | 59.15 | 46.01 | 762.9 | 60.72 |
| Log-Cubic ($\text{poly}_3(\ln C)$) | 4 | 0.6200 | 0.6072 | 57.96 | 46.17 | 763.1 | — |
| Huber Robust Semi-Log | 2 | 0.6038 | 0.5994 | 59.19 | 45.91 | 763.0 | — |
| Linear ($a + b \cdot C$) | 2 | 0.4352 | 0.4290 | 70.67 | 60.07 | 796.0 | — |

- **Why Power Law:** Pure semi-log diverges toward $-\infty$ as cost approaches zero, under-predicting ultra-cheap models by 28–43 Elo at `$0.01–$0.02` and frontier tiers by 22–39 Elo at `$10–$18`. Log-quadratic fixes that curvature (Spearman $\rho = 0.9990$ with Power Law), but the Power Law with $p = 0.1625 \in (0, 1)$ is strictly increasing and strictly concave everywhere on $(0, \infty)$ with a natural baseline floor ($\sim 884$ Elo as $C \to 0$) and diminishing marginal Elo per dollar proportional to $C^{-0.837}$.
- **Expected Curve Benchmarks:** `$0.02 → 1043.4` | `$0.10 → 1091.1` | `$0.50 → 1153.0` | `$1.00 → 1185.0` | `$2.00 → 1221.0` | `$5.00 → 1275.1` | `$10.00 → 1321.7` | `$17.89 → 1365.1`.
- **Observed-Only Check:** Fitting on the 36 observed rows alone yields nearly the same curvature ($R^2 = 0.600$ vs. $0.620$), confirming the imputed rows do not distort the underlying trend.

---

## Pareto Frontier (16 Non-Dominated Configurations)

Configurations where no cheaper model achieves a higher Arena Score (ordered by cost):

| Overall Rank | Model | Effort | Arena Cost | Arena Score | Expected Score | Score Above Expected | Source |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| 55 | **GPT-6 Luna** | low | $0.01 | 1016 | 1026.4 | **-10.4** | Obs |
| 16 | **Muse Ember** | max | $0.02 | 1097 | 1043.4 | **+53.6** | Obs |
| 38 | **GPT-6.1 Terra** | low | $0.09 | 1109 | 1087.5 | **+21.5** | Extrap |
| 29 | **GPT-6.1 Terra** | medium | $0.20 | 1153 | 1115.7 | **+37.3** | Obs |
| 17 | **GPT-6.1 Terra** | high | $0.31 | 1183 | 1132.8 | **+50.2** | Interp |
| 26 | **Gemini 4 Hydrogen** | medium | $0.41 | 1184 | 1144.4 | **+39.6** | Extrap |
| 13 | **Gemini 4 Neon** | low | $0.43 | 1206 | 1146.4 | **+59.6** | Extrap |
| 15 | **GPT-6.1 Sol** | medium | $0.50 | 1207 | 1153.0 | **+54.0** | Obs |
| 25 | **GPT-6.2 Sol** | xhigh | $0.72 | 1209 | 1169.4 | **+39.6** | Extrap |
| 19 | **GPT-6.1 Sol** | high | $0.76 | 1221 | 1171.9 | **+49.1** | Interp |
| 4 | **Gemini 4 Neon** | medium | $0.89 | 1272 | 1179.4 | **+92.6** | Extrap |
| 5 | **Gemini 4 Neon** | high | $1.70 | 1302 | 1212.2 | **+89.8** | Extrap |
| 2 | **Claude Fable 5.2** | low | $2.32 | 1350 | 1229.2 | **+120.8** | Extrap |
| 1 | **Claude Fable 5.2** | medium | $2.81 | 1365 | 1240.1 | **+124.9** | Extrap |
| 3 | **Claude Fable 5.2** | high | $6.44 | 1412 | 1291.5 | **+120.5** | Extrap |
| 8 | **Claude Fable 5.2** | max | $17.89 | 1435 | 1365.1 | **+69.9** | Obs |

---

## Full Ranking by Score Above Expected (All 93 Configurations)

The complete ranked dataset is also available as [`outputs/arena_score_vs_cost_ranking.xlsx`](outputs/arena_score_vs_cost_ranking.xlsx) (sheets: `Ranking`, `Pareto Frontier`, `Provider Summary`).

<details>
<summary>Expand full 93-row ranking table</summary>

| Rank | Model | Effort | Arena Cost | Arena Score | Expected Score | Score Above Expected | Source | Pareto |
| ---: | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| 1 | **Claude Fable 5.2** | medium | $2.81 | 1365 | 1240.1 | **+124.9** | Extrap | Yes |
| 2 | **Claude Fable 5.2** | low | $2.32 | 1350 | 1229.2 | **+120.8** | Extrap | Yes |
| 3 | **Claude Fable 5.2** | high | $6.44 | 1412 | 1291.5 | **+120.5** | Extrap | Yes |
| 4 | **Gemini 4 Neon** | medium | $0.89 | 1272 | 1179.4 | **+92.6** | Extrap | Yes |
| 5 | **Gemini 4 Neon** | high | $1.70 | 1302 | 1212.2 | **+89.8** | Extrap | Yes |
| 6 | **Claude Fable 5.2** | xhigh | $10.28 | 1412 | 1323.7 | **+88.3** | Extrap |  |
| 7 | **Gemini 4 Neon** | xhigh | $2.85 | 1314 | 1240.9 | **+73.1** | Obs |  |
| 8 | **Claude Fable 5.2** | max | $17.89 | 1435 | 1365.1 | **+69.9** | Obs | Yes |
| 9 | **Claude Opus 5.5** | xhigh | $4.49 | 1338 | 1268.3 | **+69.7** | Interp |  |
| 10 | **Gemini 4 Carbon** | high | $2.84 | 1305 | 1240.7 | **+64.3** | Obs |  |
| 11 | **Gemini 4 Hydrogen** | high | $0.91 | 1244 | 1180.5 | **+63.5** | Extrap |  |
| 12 | **Gemini 4 Carbon** | medium | $2.43 | 1293 | 1231.8 | **+61.2** | Extrap |  |
| 13 | **Gemini 4 Neon** | low | $0.43 | 1206 | 1146.4 | **+59.6** | Extrap | Yes |
| 14 | **Gemini 4 Hydrogen** | xhigh | $1.50 | 1262 | 1205.6 | **+56.4** | Obs |  |
| 15 | **GPT-6.1 Sol** | medium | $0.50 | 1207 | 1153.0 | **+54.0** | Obs | Yes |
| 16 | **Muse Ember** | max | $0.02 | 1097 | 1043.4 | **+53.6** | Obs | Yes |
| 17 | **GPT-6.1 Terra** | high | $0.31 | 1183 | 1132.8 | **+50.2** | Interp | Yes |
| 18 | **Claude Opus 5.5** | high | $2.21 | 1276 | 1226.5 | **+49.5** | Obs |  |
| 19 | **GPT-6.1 Sol** | high | $0.76 | 1221 | 1171.9 | **+49.1** | Interp | Yes |
| 20 | **GPT-6.1 Sol** | xhigh | $0.94 | 1228 | 1182.0 | **+46.0** | Interp |  |
| 21 | **GPT-6.1 Terra** | xhigh | $0.47 | 1196 | 1150.3 | **+45.7** | Interp |  |
| 22 | **Muse Ember** | xhigh | $0.02 | 1086 | 1043.4 | **+42.6** | Extrap |  |
| 23 | **GPT-6.2 Sol** | high | $0.63 | 1204 | 1163.3 | **+40.7** | Extrap |  |
| 24 | **GPT-6.1 Terra** | max | $1.14 | 1232 | 1191.5 | **+40.5** | Obs |  |
| 25 | **GPT-6.2 Sol** | xhigh | $0.72 | 1209 | 1169.4 | **+39.6** | Extrap | Yes |
| 26 | **Gemini 4 Hydrogen** | medium | $0.41 | 1184 | 1144.4 | **+39.6** | Extrap | Yes |
| 27 | **GPT-6.2 Sol** | medium | $0.47 | 1189 | 1150.3 | **+38.7** | Extrap |  |
| 28 | **Claude Opus 5.5** | max | $8.54 | 1348 | 1310.6 | **+37.4** | Obs |  |
| 29 | **GPT-6.1 Terra** | medium | $0.20 | 1153 | 1115.7 | **+37.3** | Obs | Yes |
| 30 | **Claude Opus 5.5** | medium | $1.59 | 1245 | 1208.6 | **+36.4** | Extrap |  |
| 31 | **GPT-6.1 Sol** | max | $1.45 | 1238 | 1203.8 | **+34.2** | Obs |  |
| 32 | **Gemini 4 Carbon** | low | $2.64 | 1269 | 1236.5 | **+32.5** | Extrap |  |
| 33 | **GPT-6.1 Sol** | low | $0.23 | 1153 | 1121.1 | **+31.9** | Extrap |  |
| 34 | **Gemini 4 Argon** | high | $1.41 | 1232 | 1202.3 | **+29.7** | Obs |  |
| 35 | **Claude Sonnet 5.5** | xhigh | $2.00 | 1248 | 1221.0 | **+27.0** | Interp |  |
| 36 | **MiniMax-M4** | none given | $0.72 | 1194 | 1169.4 | **+24.6** | Obs |  |
| 37 | **GPT-6.2 Sol** | max | $1.10 | 1214 | 1189.7 | **+24.3** | Obs |  |
| 38 | **GPT-6.1 Terra** | low | $0.09 | 1109 | 1087.5 | **+21.5** | Extrap | Yes |
| 39 | **GPT-6.2 Sol** | low | $0.21 | 1135 | 1117.6 | **+17.4** | Extrap |  |
| 40 | **Claude Haiku 5.5** | xhigh | $0.27 | 1141 | 1127.3 | **+13.7** | Extrap |  |
| 41 | **Claude Sonnet 5.5** | high | $0.86 | 1190 | 1177.8 | **+12.2** | Obs |  |
| 42 | **Claude Sonnet 5.5** | max | $4.56 | 1281 | 1269.3 | **+11.7** | Obs |  |
| 43 | **GPT-6 Luna** | max | $0.11 | 1100 | 1094.3 | **+5.7** | Obs |  |
| 44 | **Claude Haiku 5.5** | max | $0.48 | 1156 | 1151.2 | **+4.8** | Extrap |  |
| 45 | **Gemini 4 Argon** | medium | $1.71 | 1214 | 1212.5 | **+1.5** | Extrap |  |
| 46 | **GPT-6 Luna** | medium | $0.04 | 1061 | 1062.4 | **-1.4** | Obs |  |
| 47 | **GPT-6 Luna** | high | $0.06 | 1073 | 1074.5 | **-1.5** | Interp |  |
| 48 | **GPT-6 Astra** | high | $4.93 | 1272 | 1274.2 | **-2.2** | Extrap |  |
| 49 | **GPT-6 Luna** | xhigh | $0.08 | 1080 | 1083.7 | **-3.7** | Interp |  |
| 50 | **Claude Haiku 5.5** | high | $0.16 | 1102 | 1107.5 | **-5.5** | Obs |  |
| 51 | **GPT-6 Astra** | medium | $4.19 | 1257 | 1264.0 | **-7.0** | Extrap |  |
| 52 | **DeepSeek V4.1 Flash 1017** | max | $0.17 | 1102 | 1109.7 | **-7.7** | Obs |  |
| 53 | **GPT-6 Astra** | xhigh | $5.54 | 1272 | 1281.7 | **-9.7** | Extrap |  |
| 54 | **GPT-6.2 Astra** | high | $2.61 | 1226 | 1235.9 | **-9.9** | Extrap |  |
| 55 | **GPT-6 Luna** | low | $0.01 | 1016 | 1026.4 | **-10.4** | Obs | Yes |
| 56 | **GPT-6.2 Astra** | xhigh | $3.14 | 1236 | 1246.6 | **-10.6** | Extrap |  |
| 57 | **GPT-6.2 Astra** | medium | $2.06 | 1211 | 1222.6 | **-11.6** | Extrap |  |
| 58 | **MiMo-V2.6-Pro** | none given | $0.19 | 1102 | 1113.8 | **-11.8** | Obs |  |
| 59 | **GPT-6.1 Terra** | non-reasoning | $0.27 | 1114 | 1127.3 | **-13.3** | Extrap |  |
| 60 | **Gemini 4 Hydrogen** | low | $0.19 | 1100 | 1113.8 | **-13.8** | Extrap |  |
| 61 | **GPT-6 Astra** | low | $2.25 | 1213 | 1227.5 | **-14.5** | Extrap |  |
| 62 | **DeepSeek V4.1 Flash 1017** | high | $0.13 | 1085 | 1100.1 | **-15.1** | Extrap |  |
| 63 | **Claude Haiku 5.5** | medium | $0.07 | 1063 | 1079.4 | **-16.4** | Extrap |  |
| 64 | **Claude Opus 5.5** | low | $0.66 | 1144 | 1165.4 | **-21.4** | Extrap |  |
| 65 | **GPT-6.2 Astra** | low | $0.88 | 1157 | 1178.9 | **-21.9** | Extrap |  |
| 66 | **Inkling 2 Small** | none given | $0.27 | 1104 | 1127.3 | **-23.3** | Obs |  |
| 67 | **Claude Haiku 5.5** | low | $0.02 | 1017 | 1043.4 | **-26.4** | Extrap |  |
| 68 | **Claude Sonnet 5.5** | medium | $0.42 | 1112 | 1145.4 | **-33.4** | Extrap |  |
| 69 | **GPT-6 Astra** | max | $9.21 | 1282 | 1315.9 | **-33.9** | Obs |  |
| 70 | **Claude Fable 5.1** | xhigh | $9.20 | 1280 | 1315.8 | **-35.8** | Extrap |  |
| 71 | **Claude Fable 5.1** | high | $6.51 | 1256 | 1292.2 | **-36.2** | Extrap |  |
| 72 | **Amazon Ergo** | none given | $0.33 | 1099 | 1135.4 | **-36.4** | Obs |  |
| 73 | **GPT-6.2 Astra** | max | $4.88 | 1236 | 1273.5 | **-37.5** | Obs |  |
| 74 | **Muse Spark 1.3** | max | $0.58 | 1112 | 1159.5 | **-47.5** | Obs |  |
| 75 | **Claude Fable 5.1** | medium | $4.87 | 1225 | 1273.4 | **-48.4** | Extrap |  |
| 76 | **GPT-6 Sol** | max | $2.14 | 1176 | 1224.7 | **-48.7** | Obs |  |
| 77 | **Claude Sonnet 5.5** | low | $0.28 | 1074 | 1128.8 | **-54.8** | Extrap |  |
| 78 | **Claude Fable 5.1** | max | $10.92 | 1272 | 1328.0 | **-56.0** | Obs |  |
| 79 | **GLM-5.4** | max | $1.06 | 1131 | 1187.9 | **-56.9** | Obs |  |
| 80 | **Gemini 3.8 Flash** | medium | $0.81 | 1114 | 1174.9 | **-60.9** | Extrap |  |
| 81 | **Gemini 3.8 Flash** | high | $0.93 | 1120 | 1181.5 | **-61.5** | Obs |  |
| 82 | **GPT-6 Luna** | non-reasoning | $0.06 | 1011 | 1074.5 | **-63.5** | Extrap |  |
| 83 | **Claude Fable 5.1** | low | $3.95 | 1194 | 1260.4 | **-66.4** | Extrap |  |
| 84 | **DeepSeek V4.1 Flash 1017** | non-reasoning | $0.12 | 1029 | 1097.3 | **-68.3** | Extrap |  |
| 85 | **Grok 4.7** | low | $1.28 | 1094 | 1197.4 | **-103.4** | Extrap |  |
| 86 | **GLM-5.3** | low | $0.48 | 1046 | 1151.2 | **-105.2** | Extrap |  |
| 87 | **Muse Wonder** | high | $1.17 | 1087 | 1192.8 | **-105.8** | Extrap |  |
| 88 | **GLM-5.3** | max | $1.46 | 1096 | 1204.1 | **-108.1** | Obs |  |
| 89 | **Muse Wonder** | max | $1.75 | 1104 | 1213.7 | **-109.7** | Obs |  |
| 90 | **Grok 4.6** | xhigh | $1.89 | 1100 | 1217.9 | **-117.9** | Obs |  |
| 91 | **Grok 4.7** | high | $2.62 | 1116 | 1236.1 | **-120.1** | Extrap |  |
| 92 | **Grok 4.7** | xhigh | $3.26 | 1116 | 1248.8 | **-132.8** | Obs |  |
| 93 | **Claude Opus 5** | max | $9.68 | 1179 | 1319.4 | **-140.4** | Obs |  |

</details>

---

## Reproducing the Analysis

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analyze.py
```

### Repository Structure

```text
.
├── analyze.py                                          # API-cost imputation, curve fitting, and plotting
├── analyze_subscriptions.py                            # Per-model subscription subsidy & value analysis
├── data/
│   ├── Artificial Analysis vs. Arena Score and Cost.xlsx
│   └── subscription_subsidies.xlsx                     # Measured per-model subsidy multipliers (Dec 2026)
├── outputs/
│   ├── arena_score_vs_cost_ranking.xlsx                # Full 93-row API-cost ranking workbook
│   ├── arena_score_vs_cost_ranking.png                 # API-cost two-panel figure
│   ├── subscription_model_ranking.xlsx                 # Full 74-row subscription-adjusted ranking workbook
│   └── subscription_score_vs_cost_ranking.png          # Subscription-adjusted two-panel figure
├── requirements.txt
├── LICENSE
├── README.md                                           # API-cost tokenomics report
└── SUBSCRIPTIONS.md                                    # Per-model subscription tokenomics report
```
