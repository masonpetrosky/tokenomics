# Tokenomics · Arena quality and API cost

On **December 15, 2026**, the [Agent Arena Index](https://arena.ai/leaderboard/agent) reported **1,433** for Claude Fable 5.2 (max), the highest score in the dataset. The 20% implied win-rate cutoff is now **1,192.2 Elo**. After excluding superseded generations, **32 configurations across 9 models** qualify. Arena supplies scores and median costs per task for 13 of them. The other 19 are estimates based on the same models at different effort settings.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/arena_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Fable 5.2 Low** leads at an estimated `$1.53` per task and +48.76 Elo above the fitted curve. **Medium** is a close second at `$1.84` and +48.59 Elo. Medium buys about 14 additional Elo for 31 cents. [GPT-6.3 Astra Medium](https://arena.ai/leaderboard/agent/models/gpt-6.3-astra-medium-vw98) ranks fifth and leads the measured settings at `$0.80` and 1,270 Elo.

All five Fable 5.2 efforts are on the API Pareto frontier. At **xHigh**, the estimate is 1,414.3 Elo for `$6.44`, about 17.4 Elo above High for an extra `$2.34` per task. No cheaper setting matches that score. The fitted curve predicts 1,422.8 Elo at that price, so xHigh ranks **ninth** in value at **−8.4 Elo**. Only Max has a measured Arena result for Fable 5.2.

![API scores, costs, Pareto settings and value ranking](outputs/arena_score_vs_cost_ranking.png)

## Reading the rankings

- **Pareto efficiency** means no alternative costs less for equal or better quality, or scores higher at the same price.
- **Value** is the setting’s Arena score minus the fitted score at its cost. The curve follows the efficient settings and smooths over individual price differences. An efficient setting can sit below that curve.
- **Observed Only** and provider selections in the [explorer](https://masonpetrosky.github.io/tokenomics/) refit the frontier for the selected group. Search, sorting and the Pareto filter preserve the ranks within that group.

## API Pareto frontier

★ marks a Pareto-efficient setting. **Bold** marks measured Arena scores and API costs. All ranks and differences use full precision before rounding for display.

| Rank | Setting | Cost/task | Arena Elo | Fitted Elo | Value | Score source |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 8 ★ | Gemini 4 Neon Low | $0.41 | 1210.6 | 1216.4 | -5.8 | Extrapolated |
| 16 ★ | GPT-6.1 Sol High | $0.65 | 1218.1 | 1250.7 | -32.7 | Interpolated |
| 19 ★ | GPT-6.1 Sol xHigh | $0.79 | 1225.8 | 1265.6 | -39.8 | Interpolated |
| 5 ★ | **GPT-6.3 Astra Medium** | $0.80 | 1270 | 1266.6 | +3.4 | Observed |
| 3 ★ | Gemini 4 Neon Medium | $0.83 | 1278.9 | 1269.4 | +9.5 | Extrapolated |
| 6 ★ | GPT-6.3 Astra High | $1.47 | 1310.6 | 1312.2 | -1.6 | Interpolated |
| 1 ★ | Claude Fable 5.2 Low | $1.53 | 1363.8 | 1315.0 | +48.8 | Extrapolated |
| 2 ★ | Claude Fable 5.2 Medium | $1.84 | 1377.6 | 1329.1 | +48.6 | Extrapolated |
| 4 ★ | Claude Fable 5.2 High | $4.10 | 1396.9 | 1389.0 | +7.9 | Extrapolated |
| 9 ★ | Claude Fable 5.2 xHigh | $6.44 | 1414.3 | 1422.8 | -8.4 | Extrapolated |
| 15 ★ | **Claude Fable 5.2 Max** | $10.99 | 1433 | 1462.8 | -29.8 | Observed |

## All 32 qualifying settings

| Rank | Setting | Cost/task | Arena Elo | Fitted Elo | Value | Score source |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 ★ | Claude Fable 5.2 Low | $1.53 | 1363.8 | 1315.0 | +48.8 | Extrapolated |
| 2 ★ | Claude Fable 5.2 Medium | $1.84 | 1377.6 | 1329.1 | +48.6 | Extrapolated |
| 3 ★ | Gemini 4 Neon Medium | $0.83 | 1278.9 | 1269.4 | +9.5 | Extrapolated |
| 4 ★ | Claude Fable 5.2 High | $4.10 | 1396.9 | 1389.0 | +7.9 | Extrapolated |
| 5 ★ | **GPT-6.3 Astra Medium** | $0.80 | 1270 | 1266.6 | +3.4 | Observed |
| 6 ★ | GPT-6.3 Astra High | $1.47 | 1310.6 | 1312.2 | -1.6 | Interpolated |
| 7 | Gemini 4 Neon High | $1.55 | 1314.3 | 1316.0 | -1.7 | Extrapolated |
| 8 ★ | Gemini 4 Neon Low | $0.41 | 1210.6 | 1216.4 | -5.8 | Extrapolated |
| 9 ★ | Claude Fable 5.2 xHigh | $6.44 | 1414.3 | 1422.8 | -8.4 | Extrapolated |
| 10 | GPT-6.3 Astra xHigh | $2.02 | 1327.1 | 1335.8 | -8.7 | Interpolated |
| 11 | GPT-6.1 Terra xHigh | $0.41 | 1202.1 | 1217.2 | -15.1 | Interpolated |
| 12 | **Gemini 4 Neon xHigh** | $2.55 | 1331 | 1353.4 | -22.4 | Observed |
| 13 | **GPT-6.1 Sol Medium** | $0.44 | 1197 | 1221.8 | -24.8 | Observed |
| 14 | Gemini 4 Carbon Medium | $1.91 | 1302.9 | 1331.8 | -28.9 | Extrapolated |
| 15 ★ | **Claude Fable 5.2 Max** | $10.99 | 1433 | 1462.8 | -29.8 | Observed |
| 16 ★ | GPT-6.1 Sol High | $0.65 | 1218.1 | 1250.7 | -32.7 | Interpolated |
| 17 | **Gemini 4 Carbon High** | $2.22 | 1310 | 1343.0 | -33.0 | Observed |
| 18 | Gemini 4 Hydrogen High | $0.93 | 1244.7 | 1278.0 | -33.3 | Extrapolated |
| 19 ★ | GPT-6.1 Sol xHigh | $0.79 | 1225.8 | 1265.6 | -39.8 | Interpolated |
| 20 | Gemini 4 Carbon Low | $2.07 | 1294.6 | 1337.8 | -43.2 | Extrapolated |
| 21 | **GPT-6.1 Terra Max** | $0.97 | 1236 | 1281.0 | -45.0 | Observed |
| 22 | **Gemini 4 Hydrogen xHigh** | $1.51 | 1267 | 1314.1 | -47.1 | Observed |
| 23 | **GPT-6.3 Astra Max** | $4.25 | 1340 | 1391.7 | -51.7 | Observed |
| 24 | **GPT-6.1 Sol Max** | $1.18 | 1234 | 1295.7 | -61.7 | Observed |
| 25 | Claude Opus 5.5 xHigh | $4.52 | 1331.7 | 1396.3 | -64.6 | Interpolated |
| 26 | **Claude Sonnet 5.5 High** | $1.00 | 1218 | 1283.3 | -65.3 | Observed |
| 27 | Claude Opus 5.5 Medium | $1.78 | 1258.3 | 1326.3 | -68.0 | Extrapolated |
| 28 | **Claude Opus 5.5 High** | $2.44 | 1281 | 1350.1 | -69.1 | Observed |
| 29 | **Claude Opus 5.5 Max** | $7.91 | 1361 | 1438.2 | -77.2 | Observed |
| 30 | Claude Sonnet 5.5 xHigh | $2.18 | 1254.8 | 1341.7 | -86.9 | Interpolated |
| 31 | **Claude Sonnet 5.5 Max** | $4.69 | 1277 | 1399.0 | -122.0 | Observed |
| 32 | GPT-6.3 Astra Persistent | $11.74 | 1339.5 | 1467.8 | -128.3 | Interpolated |

### Provider results in Elo

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Google | 9 | -22.9 | -28.9 | +9.5 |
| OpenAI | 11 | -36.9 | -32.7 | +3.4 |
| Anthropic | 12 | -40.5 | -65.0 | +48.8 |

## Inputs and estimation

The [source workbook](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) and [AA-Briefcase scores](data/aa_briefcase_elo.csv) cover 100 model and effort combinations. The 39 observed rows use the overall **[Agent Arena Index](https://arena.ai/leaderboard/agent)** and **P50 cost per task** in USD, rounded to whole points and cents as displayed. The [December 15 snapshot](https://arena.ai/leaderboard/agent?stream=top) includes 79 Arena entries. Matching requires the same model version and effort. For example, the DeepSeek V4.1 Flash 1017 row uses the [October 17 version](https://arena.ai/leaderboard/agent/models/deepseek-v4.1-flash-20261017-max-wzul), which is distinct from the December 14 release. The other 61 rows retain blank Arena inputs for imputation.

The threshold is $S \ge 1433 - 400\log_{10}(4) \approx 1192.2$. Fifteen otherwise qualifying configurations belong to superseded models (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra` and `GPT-6.2 Astra`). GPT-6.1 Sol remains eligible because it outscores GPT-6.2 Sol. The 32 active configurations include 13 observed scores, 8 interpolations and 11 extrapolations. `Source` describes the score. For GPT-6.3 Astra (persistent), the Briefcase average falls between medium and max, but the AA cost exceeds both, so only the cost requires extrapolation.

Each setting has one score and one price. We keep reported Arena values. The score and API cost source columns identify how each missing value was filled.

1. **Score.** We use 50% AA-Briefcase Analytical Quality Elo and 50% Presentation Elo. Between two measured settings of the same model, we interpolate on this average. Outside that span, we start from the nearest measured setting and add 0.2854 Arena Elo per additional Briefcase point. We fit the slope using within-model differences at or above 1,100 Arena Elo. All 60 adjacent standard effort increases in the dataset raised the 50/50 score. The estimates use the actual score differences.
2. **Cost.** We interpolate log costs between same-model anchors, preferring prices above the `$0.01` reporting floor. For extrapolation the estimated cost is the anchor price times the AA cost ratio raised to 0.9188. The regression uses 38 uncensored measurements and accounts for rounding to cents.
3. **Ranking.** We find the efficient settings at full precision and fit one [Akaike-weighted curve](frontier.py) to their costs and Arena scores. It combines semi-log, Box-Cox and shifted-log fits using corrected Akaike weights. We evaluate that curve at every setting's own cost and rank the resulting Elo differences from highest to lowest.

### Validation

The [API workbook](outputs/arena_score_vs_cost_ranking.xlsx) includes `Effort Holdouts`. Each check hides one measured score before selecting the anchors and refitting the score slope. The ten predictions cover five distinct model pairs in both directions. Mean absolute error is 21.90 Elo and root mean squared error is 24.43 Elo. The data support treating Low and Medium as close in value.

`Observed Sensitivity` refits the curve on 13 measured settings. Seven are efficient in that comparison. Fable 5.2 Max (+23.8) and Astra Medium (+21.1) lead the refit.

<details>
<summary>API frontier fit diagnostics</summary>

| Candidate Model (Point-Estimate Pareto Frontier, $n = 11$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1283.3 + 74.9\ln C$)** | **2** | **Yes** | **0.8748** | **0.8609** | **27.88** | **21.49** | **82.6** | **87.3%** | **33.96** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9231 | 0.9039 | 21.85 | 17.43 | 82.5 | — | 32.02 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8748** | **0.8435** | **27.88** | **21.49** | **87.9** | **6.4%** | **33.96** |
| **Shifted Log ($1283.3 + 74.9\ln(C + 0.000)$)** | **3** | **Yes** | **0.8748** | **0.8435** | **27.88** | **21.49** | **87.9** | **6.4%** | **33.96** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.6065 | 0.5628 | 49.43 | 43.10 | 95.2 | — | — |

</details>

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

This rebuilds both workbooks, three figures and `docs/index.html`. Update the source workbook and matching Briefcase data when new measurements arrive. Files in `research/` and archived interval data are independent of the build.
