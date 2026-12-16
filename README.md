# Tokenomics · Arena quality and API cost

On **December 15, 2026**, the [Agent Arena Index](https://arena.ai/leaderboard/agent) reported **1,433** for Claude Fable 5.2 (max), the highest score in the dataset. The 20% implied win-rate cutoff is now **1,192.2 Elo**. After excluding superseded generations, **32 configurations across 9 models** qualify. Arena supplies scores and median costs per task for 13 of them. The other 19 are estimates based on the same models at different effort settings.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/arena_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

## Which settings offer the best value?

**Claude Fable 5.2 Medium** leads at an estimated `$1.84` per task and +38.3 Elo above the fitted curve. Low costs `$1.53` and averages +35.4 Elo. Their 95% ranges overlap substantially. **GPT-6.3 Astra Medium** is the highest-ranked measured setting, sixth overall at `$0.80` and 1,270 Elo. [Arena’s Medium result](https://arena.ai/leaderboard/agent/models/gpt-6.3-astra-medium-vw98) and its Max result bracket estimates for High and xHigh.

A **Pareto** setting has no cheaper alternative with at least as much quality and no equally priced alternative with higher quality. **Value** is a different question. In each draw we subtract the fitted frontier at the setting’s cost from its quality. The ranking averages those differences. A setting can be Pareto efficient and still fall below the smooth fitted curve.

![API point estimates, mean fitted frontier and value differences](outputs/arena_score_vs_cost_ranking.png)

## Why Fable xHigh can miss the frontier

Only **Max** has a measured Arena score for Fable 5.2. Its reported 95% interval is 1,399–1,466. The 50/50 Briefcase inputs for High and xHigh are 1,720 and 1,781. In every ordered simulation, xHigh matches or exceeds High. With a quality tie, the cheaper setting wins.

| Effort | Cost/task | Arena Elo | Ordered Pareto | Unconstrained Pareto | Cheaper tie | Value rank |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Low | $1.53 | 1363.8 | 81.25% | 82.19% | 2.52% | 2 |
| Medium | $1.84 | 1377.6 | 72.71% | 71.81% | 22.42% | 1 |
| High | $4.10 | 1396.9 | 76.52% | 74.54% | 19.12% | 3 |
| xHigh | $6.44 | 1414.3 | 76.90% | 76.66% | 21.32% | 9 |
| Max | $10.99 | 1433.0 | 81.49% | 80.33% | 18.45% | 13 |

Of 10,000 draws, **7,690** put xHigh on the API frontier. In **2,132**, another setting matched its quality at a lower price, including High in 2,131. In the remaining **178**, a cheaper setting beat it without a cheaper tie. The model creates ties when it reconciles conflicting estimates. Their frequency depends on the method used to enforce ordering.

The explorer’s **Effort order** control compares identical simulations with and without ordering. Standard presets support API pricing and all three subscription tiers. Changing the providers, using observed-only mode or moving a slider refits a point-estimate curve. Search and sorting leave the comparison group intact. The error bars show one approximate standard error around point inputs. Hover over a measured point for the reported Arena interval.

## Inputs and calibration

The [source workbook](data/Artificial%20Analysis%20vs.%20Arena%20Score%20and%20Cost.xlsx) and [AA-Briefcase scores](data/aa_briefcase_elo.csv) cover 100 model and effort combinations. The 39 observed rows use the overall **[Agent Arena Index](https://arena.ai/leaderboard/agent)** and **P50 cost per task** in USD, rounded to whole points and cents as displayed. The [December 15 snapshot](https://arena.ai/leaderboard/agent?stream=top) includes 79 Arena entries. Matching requires the same model version and effort. For example, the DeepSeek V4.1 Flash 1017 row uses the [October 17 version](https://arena.ai/leaderboard/agent/models/deepseek-v4.1-flash-20261017-max-wzul), which is distinct from the December 14 release. The other 61 rows retain blank Arena inputs for imputation.

The threshold is $S \ge 1433 - 400\log_{10}(4) \approx 1192.2$. Fifteen otherwise qualifying configurations belong to superseded models (`Claude Fable 5.1`, `Claude Opus 5`, `Gemini 4 Argon`, `GPT-6 Astra` and `GPT-6.2 Astra`). GPT-6.1 Sol remains eligible because it outscores GPT-6.2 Sol. The 32 active configurations include 13 observed scores, 8 interpolations and 11 extrapolations. `Source` describes the score. For GPT-6.3 Astra (persistent), the Briefcase average falls between medium and max, but the AA cost exceeds both, so only the cost requires extrapolation.

- **Scores.** The only AA quality input is the arithmetic mean of Analytical Quality Elo and Presentation Elo. The point estimate interpolates between measured scores or extrapolates from the nearest same-model score using a within-model slope of 0.2854 ± 0.0458. The calibration floor is 1,100 Arena Elo. We retain all reported scores and use the point estimates to fix eligibility across scenarios.
- **Arena costs.** The model interpolates log costs between uncensored same-model anchors above `$0.01`. For extrapolation, the within-model weighted log-log cost elasticity is $\hat{\beta}_{\text{cost}} = 0.9188 \pm 0.0372$ ($\text{df}=5$, log-cost residual SD 0.1070, 38 uncensored rows). The weights account for rounding to cents.

### What changes in the simulations

1. [Reported 95% intervals](data/arena_score_intervals.csv) come from the [Agent Arena leaderboard](https://arena.ai/leaderboard/agent) for the same 39 measured settings. The loader checks the model, effort and reported score. We approximate the sampling standard error as interval width divided by 3.92. This uses a normal approximation and treats reporting errors as independent because the joint sampling distribution is unavailable. See [Arena’s methodology](https://arena.ai/blog/agent-arena-methodology).
2. [The quality model](quality.py) fits differences within each model by restricted maximum likelihood, accounting for sampling variance. Five distinct model gaps give a slope of 0.2933 ± 0.0537 and residual standard deviation of 14.55 Elo per effort, or 20.58 per two-effort difference before ordering. We condition on all available measurements for each model. Each draw shares a positive slope across models and a baseline within each model. No effort correlation percentage is specified. The fitted residual variance stays fixed across draws.
3. We apply **Low ≤ Medium ≤ High ≤ xHigh ≤ Max** within the same model version before filtering. All 60 adjacent steps with both Briefcase scores rose, including 15 of 15 High-to-xHigh steps. For measured efforts we reconcile any reversed simulated scores by least-squares isotonic regression. We then fit unmeasured blocks between those bounds, pooling reversals into ties. An estimated setting cannot move a measured bound. Persistent, non-reasoning and unspecified effort have no order constraint. Measured costs stay fixed. Estimated costs use a shared positive Student-t elasticity draw and same-model cost anchors. Prices have no effort constraint.
4. [Each frontier fit](frontier.py) combines semi-log, Box-Cox and shifted-log curves on that draw’s efficient settings using corrected Akaike weights. Across 10,000 draws the API frontier averages 9.1 settings and 26.01 Elo RMSE. Mean weights are 93.6%, 3.2% and 3.2%. `Mean Quality` minus `Expected Score` equals `Score Above Expected` before display rounding. Simulation ranges are the 2.5th and 97.5th percentiles of that difference. The reported Arena interval describes measurement uncertainty separately.

### Validation and sensitivity

Each holdout hides one score and its interval, refits the slopes and variance, and predicts it from other efforts. Ten predictions cover only **five model pairs** in both directions. None directly tests Fable High versus xHigh. Ordering changes the simulated mean error very little. These results support keeping the simpler point predictions for display and treating ordering as an assumption.

| Prediction of held-out Arena score | RMSE | Mean absolute error |
| --- | ---: | ---: |
| 50/50 point estimate | 24.43 | 21.90 |
| Unconstrained simulation mean | 26.19 | 23.62 |
| Ordered simulation mean | 26.04 | 23.58 |

The [workbook](outputs/arena_score_vs_cost_ranking.xlsx) lists each prediction and signed error (prediction minus report) in `Effort Holdouts`. `Effort Sensitivity` compares both scenarios. No API rank moves by more than one place from ordering alone. `Observed Sensitivity` refits the point frontier on the 13 measured settings. Seven are efficient. Fable 5.2 Max (+23.8) and Astra Medium (+21.1) lead that refit. The measured settings’ ranks correlate at 0.929 (Spearman) with their order in the full ranking.

<details>
<summary>Point frontier diagnostics</summary>

| Candidate Model (Point-Estimate Pareto Frontier, $n = 11$) | $k_{\text{reg}}$ | Monotone | Frontier $R^2$ | Adj. $R^2$ | RMSE (Elo) | MAE (Elo) | $\text{AIC}_c$ | Point $\text{AIC}_c$ Wt | LOO-CV RMSE |
| --- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Semi-Log ($1283.3 + 74.9\ln C$)** | **2** | **Yes** | **0.8748** | **0.8609** | **27.88** | **21.49** | **82.6** | **87.3%** | **33.96** |
| Log-Quadratic ($\text{poly}_2(\ln C)$) *(diag. only)* | 3 | No | 0.9231 | 0.9039 | 21.85 | 17.43 | 82.5 | — | 32.02 |
| **Box-Cox Power ($p \in [0, 0.25]$, limit $p \to 0$)** | **3** | **Yes** | **0.8748** | **0.8435** | **27.88** | **21.49** | **87.9** | **6.4%** | **33.96** |
| **Shifted Log ($1283.3 + 74.9\ln(C + 0.000)$)** | **3** | **Yes** | **0.8748** | **0.8435** | **27.88** | **21.49** | **87.9** | **6.4%** | **33.96** |
| Linear ($a + b \cdot C$) | 2 | Yes | 0.6065 | 0.5628 | 49.43 | 43.10 | 95.2 | — | — |

</details>

## Point-estimate Pareto frontier

| Rank | Setting | Cost/task | Arena Elo | Mean quality | Frontier | Value | 95% range | Pareto % | Cheaper tie | Source |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 ★ | Gemini 4 Neon Low | $0.41 | 1210.6 | 1207.7 | 1229.4 | -21.7 | [-76.7, +18.5] | 76.0% | 0.0% | Extrapolated |
| 17 ★ | GPT-6.1 Sol High | $0.65 | 1218.1 | 1218.0 | 1261.8 | -43.8 | [-100.4, +0.2] | 39.3% | 12.4% | Interpolated |
| 19 ★ | GPT-6.1 Sol xHigh | $0.79 | 1225.8 | 1228.8 | 1276.2 | -47.4 | [-102.2, -5.8] | 21.3% | 31.8% | Interpolated |
| 6 ★ | **GPT-6.3 Astra Medium** | $0.80 | 1270.0 | 1267.3 | 1277.3 | -10.0 | [-56.8, +23.6] | 68.9% | 0.0% | Observed |
| 4 ★ | Gemini 4 Neon Medium | $0.83 | 1278.9 | 1277.7 | 1280.3 | -2.7 | [-50.1, +37.0] | 76.6% | 0.2% | Extrapolated |
| 5 ★ | GPT-6.3 Astra High | $1.47 | 1310.6 | 1312.4 | 1321.4 | -9.0 | [-69.4, +42.2] | 44.5% | 1.6% | Interpolated |
| 2 ★ | Claude Fable 5.2 Low | $1.53 | 1363.8 | 1359.6 | 1324.2 | +35.4 | [-10.0, +80.6] | 81.2% | 2.5% | Extrapolated |
| 1 ★ | Claude Fable 5.2 Medium | $1.84 | 1377.6 | 1376.1 | 1337.8 | +38.3 | [-1.6, +78.0] | 72.7% | 22.4% | Extrapolated |
| 3 ★ | Claude Fable 5.2 High | $4.10 | 1396.9 | 1395.0 | 1395.5 | -0.5 | [-36.3, +29.8] | 76.5% | 19.1% | Extrapolated |
| 9 ★ | Claude Fable 5.2 xHigh | $6.44 | 1414.3 | 1412.4 | 1428.1 | -15.8 | [-57.1, +11.1] | 76.9% | 21.3% | Extrapolated |
| 13 ★ | **Claude Fable 5.2 Max** | $10.99 | 1433.0 | 1432.7 | 1467.0 | -34.3 | [-111.6, +3.0] | 81.5% | 18.4% | Observed |

## All 32 qualifying settings

★ marks the point-estimate Pareto frontier. **Bold settings** have measured scores and costs. The 95% range describes simulated value. The cheaper-tie column counts draws with an equally good alternative at a lower cost. Rounding happens after ranking.

| Rank | Setting | Cost/task | Arena Elo | Mean quality | Frontier | Value | 95% range | Pareto % | Cheaper tie | Source |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 ★ | Claude Fable 5.2 Medium | $1.84 | 1377.6 | 1376.1 | 1337.8 | +38.3 | [-1.6, +78.0] | 72.7% | 22.4% | Extrapolated |
| 2 ★ | Claude Fable 5.2 Low | $1.53 | 1363.8 | 1359.6 | 1324.2 | +35.4 | [-10.0, +80.6] | 81.2% | 2.5% | Extrapolated |
| 3 ★ | Claude Fable 5.2 High | $4.10 | 1396.9 | 1395.0 | 1395.5 | -0.5 | [-36.3, +29.8] | 76.5% | 19.1% | Extrapolated |
| 4 ★ | Gemini 4 Neon Medium | $0.83 | 1278.9 | 1277.7 | 1280.3 | -2.7 | [-50.1, +37.0] | 76.6% | 0.2% | Extrapolated |
| 5 ★ | GPT-6.3 Astra High | $1.47 | 1310.6 | 1312.4 | 1321.4 | -9.0 | [-69.4, +42.2] | 44.5% | 1.6% | Interpolated |
| 6 ★ | **GPT-6.3 Astra Medium** | $0.80 | 1270.0 | 1267.3 | 1277.3 | -10.0 | [-56.8, +23.6] | 68.9% | 0.0% | Observed |
| 7 | GPT-6.3 Astra xHigh | $2.02 | 1327.1 | 1331.2 | 1344.2 | -13.0 | [-76.3, +38.8] | 17.3% | 18.8% | Interpolated |
| 8 | Gemini 4 Neon High | $1.55 | 1314.3 | 1312.2 | 1325.3 | -13.2 | [-66.8, +29.0] | 35.9% | 5.1% | Extrapolated |
| 9 ★ | Claude Fable 5.2 xHigh | $6.44 | 1414.3 | 1412.4 | 1428.1 | -15.8 | [-57.1, +11.1] | 76.9% | 21.3% | Extrapolated |
| 10 ★ | Gemini 4 Neon Low | $0.41 | 1210.6 | 1207.7 | 1229.4 | -21.7 | [-76.7, +18.5] | 76.0% | 0.0% | Extrapolated |
| 11 | GPT-6.1 Terra xHigh | $0.41 | 1202.1 | 1200.8 | 1229.7 | -28.9 | [-93.4, +10.9] | 66.1% | 0.0% | Interpolated |
| 12 | **Gemini 4 Neon xHigh** | $2.55 | 1331.0 | 1331.2 | 1361.2 | -29.9 | [-79.6, +8.1] | 3.5% | 20.8% | Observed |
| 13 ★ | **Claude Fable 5.2 Max** | $10.99 | 1433.0 | 1432.7 | 1467.0 | -34.3 | [-111.6, +3.0] | 81.5% | 18.4% | Observed |
| 14 | **GPT-6.1 Sol Medium** | $0.44 | 1197.0 | 1195.0 | 1234.0 | -39.0 | [-92.3, -4.1] | 32.9% | 0.0% | Observed |
| 15 | Gemini 4 Carbon Medium | $1.91 | 1302.9 | 1299.6 | 1340.2 | -40.6 | [-96.0, +2.7] | 3.9% | 17.2% | Extrapolated |
| 16 | **Gemini 4 Carbon High** | $2.22 | 1310.0 | 1309.9 | 1351.1 | -41.2 | [-87.2, -8.9] | 0.1% | 34.7% | Observed |
| 17 ★ | GPT-6.1 Sol High | $0.65 | 1218.1 | 1218.0 | 1261.8 | -43.8 | [-100.4, +0.2] | 39.3% | 12.4% | Interpolated |
| 18 | Gemini 4 Hydrogen High | $0.93 | 1244.7 | 1242.8 | 1288.5 | -45.7 | [-104.1, +3.2] | 14.3% | 0.0% | Extrapolated |
| 19 ★ | GPT-6.1 Sol xHigh | $0.79 | 1225.8 | 1228.8 | 1276.2 | -47.4 | [-102.2, -5.8] | 21.3% | 31.8% | Interpolated |
| 20 | **GPT-6.3 Astra Max** | $4.25 | 1340.0 | 1346.6 | 1398.2 | -51.6 | [-122.1, +1.3] | 10.5% | 25.8% | Observed |
| 21 | Gemini 4 Carbon Low | $2.07 | 1294.6 | 1290.1 | 1346.2 | -56.1 | [-116.5, -8.4] | 0.6% | 30.6% | Extrapolated |
| 22 | **Gemini 4 Hydrogen xHigh** | $1.51 | 1267.0 | 1266.8 | 1323.2 | -56.4 | [-99.6, -22.6] | 2.3% | 13.8% | Observed |
| 23 | **GPT-6.1 Terra Max** | $0.97 | 1236.0 | 1234.6 | 1291.2 | -56.6 | [-99.9, -25.0] | 0.2% | 2.6% | Observed |
| 24 | Claude Opus 5.5 Medium | $1.78 | 1258.3 | 1267.6 | 1335.0 | -67.5 | [-122.4, -21.6] | 1.7% | 0.5% | Extrapolated |
| 25 | **GPT-6.1 Sol Max** | $1.18 | 1234.0 | 1236.6 | 1305.4 | -68.8 | [-112.0, -36.5] | 0.1% | 44.6% | Observed |
| 26 | **Claude Opus 5.5 High** | $2.44 | 1281.0 | 1283.8 | 1358.0 | -74.1 | [-122.0, -38.8] | 0.0% | 25.4% | Observed |
| 27 | **Claude Sonnet 5.5 High** | $1.00 | 1218.0 | 1216.8 | 1293.4 | -76.6 | [-122.5, -38.8] | 0.0% | 0.0% | Observed |
| 28 | Claude Opus 5.5 xHigh | $4.52 | 1331.7 | 1323.4 | 1402.6 | -79.3 | [-153.3, -20.9] | 1.2% | 1.6% | Interpolated |
| 29 | **Claude Opus 5.5 Max** | $7.91 | 1361.0 | 1351.0 | 1443.1 | -92.1 | [-172.6, -36.4] | 1.5% | 7.7% | Observed |
| 30 | Claude Sonnet 5.5 xHigh | $2.18 | 1254.8 | 1255.3 | 1349.8 | -94.5 | [-155.7, -39.8] | 0.0% | 2.3% | Interpolated |
| 31 | GPT-6.3 Astra Persistent | $11.74 | 1339.5 | 1348.0 | 1471.8 | -123.8 | [-227.3, -47.4] | 1.1% | 0.0% | Interpolated |
| 32 | **Claude Sonnet 5.5 Max** | $4.69 | 1277.0 | 1279.6 | 1405.3 | -125.7 | [-195.9, -71.1] | 0.0% | 12.2% | Observed |

Mean and median differences from the fitted curve are −34.2 and −40.6 Elo for Google, −44.7 and −43.8 for OpenAI, and −48.9 and −70.8 for Anthropic.

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

The pipeline regenerates both workbooks, three charts and `docs/index.html`. For new measurements, update the score workbook and matching interval snapshot together.
