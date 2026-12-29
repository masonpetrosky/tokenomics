# Tokenomics · Agent Arena quality and cost per task

**GPT-6.3 Astra Medium** is the best value among the 13 settings measured by [Agent Arena](https://arena.ai/leaderboard/agent) on **December 28, 2026**. It scores **1,309** for **`$0.80` per task**, 34.1 points above the line fitted to measured settings. **Claude Fable 5.2 Max** has the highest score at 1,441 for `$11.09`.

[All 49 settings](https://masonpetrosky.github.io/tokenomics/) · [Measured only](https://masonpetrosky.github.io/tokenomics/?measured=1) · [API workbook](outputs/arena_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

**GPT-6.3 Astra Low** leads the full ranking. We estimate **1,271.6** points and **`$0.369` per task** from the Medium measurement. That puts Low 34.7 points above the fitted line and 5.4 ahead of Gemini Helium Low. Both scores and costs are estimates, and Helium’s measurement is preliminary. See the [holdout results](#how-much-confidence-should-you-put-in-the-estimates) before interpreting small gaps.

## Measured only

Arena reports the overall Agent Arena Index and median cost per task. We match the exact model version and reasoning effort, preserve both numbers, and fit this view to the eight efficient measured settings. The same setting can have a different value or rank when the comparison set changes. Astra Medium ranks fourth when we include estimates.

★ marks an efficient setting. **Bold** marks an Arena measurement. † marks a preliminary measurement or an estimate based on one. All comparisons use unrounded values.

| Rank | Setting | $/task | Arena | Fitted | Value | Source |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 ★ | **GPT-6.3 Astra Medium** | $0.80 | 1,309 | 1,274.9 | +34.1 | Measured |
| 2 ★ | **Claude Opus 5.6 High** | $2.45 | 1,380 | 1,355.2 | +24.8 | Measured |
| 3 ★ | **GPT-6.3 Astra Max** | $3.94 | 1,395 | 1,389.2 | +5.8 | Measured |
| 4 ★ | **Muse Ember 1.1 Max** † | $0.06 | 1,091 | 1,089.3 | +1.7 | Measured |
| 5 ★ | **GPT-6.1 Terra Medium** | $0.18 | 1,166 | 1,168.0 | -2.0 | Measured |
| 6 | **Claude Sonnet 5.6 Max** | $2.49 | 1,349 | 1,356.3 | -7.3 | Measured |
| 7 | **Gemini Helium xHigh** † | $1.12 | 1,284 | 1,299.1 | -15.1 | Measured |
| 8 ★ | **Claude Haiku 5.5 High** | $0.11 | 1,112 | 1,132.7 | -20.7 | Measured |
| 9 ★ | **Gemini 4 Carbon High** | $1.83 | 1,313 | 1,334.3 | -21.3 | Measured |
| 10 | **Gemini 4 Neon xHigh** | $2.55 | 1,336 | 1,358.0 | -22.0 | Measured |
| 11 ★ | **Claude Fable 5.2 Max** | $11.09 | 1,441 | 1,463.4 | -22.4 | Measured |
| 12 | **GPT-6.1 Terra Max** | $1.01 | 1,237 | 1,291.7 | -54.7 | Measured |
| 13 | **GPT-6.2 Sol Max** | $1.06 | 1,219 | 1,295.1 | -76.1 | Measured |

## All 49 settings

The [explorer](https://masonpetrosky.github.io/tokenomics/) includes 11 models released less than three months before the Arena snapshot. Of the 49 settings, 13 are measured, four are interpolated and 32 are extrapolated. All 19 efficient settings appear with a star. The [workbook](outputs/arena_score_vs_cost_ranking.xlsx) also lists them in price order.

![Agent Arena scores and cost per task, with measured settings marked by diamonds](outputs/arena_score_vs_cost_ranking.png)

| Rank | Setting | $/task | Arena | Fitted | Value | Source |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 ★ | GPT-6.3 Astra Low | $0.369 | 1,271.6 | 1,236.9 | +34.7 | Extrapolated |
| 2 ★ | Gemini Helium Low † | $0.071 | 1,150.3 | 1,121.1 | +29.3 | Extrapolated |
| 3 ★ | Claude Opus 5.6 Low | $1.690 | 1,362.0 | 1,343.6 | +18.4 | Extrapolated |
| 4 ★ | **GPT-6.3 Astra Medium** | $0.80 | 1,309 | 1,291.2 | +17.8 | Measured |
| 5 ★ | Claude Opus 5.6 Medium | $1.959 | 1,369.2 | 1,354.0 | +15.2 | Extrapolated |
| 6 | Claude Sonnet 5.6 Low | $0.462 | 1,267.4 | 1,252.6 | +14.8 | Extrapolated |
| 7 ★ | **Claude Opus 5.6 High** | $2.45 | 1,380 | 1,369.6 | +10.4 | Measured |
| 8 ★ | Claude Sonnet 5.6 Medium | $0.580 | 1,278.5 | 1,268.6 | +9.9 | Extrapolated |
| 9 ★ | Gemini Helium Medium † | $0.184 | 1,196.6 | 1,188.1 | +8.5 | Extrapolated |
| 10 ★ | GPT-6.3 Astra High | $1.465 | 1,341.6 | 1,333.6 | +8.1 | Interpolated |
| 11 | Gemini 4 Neon Low | $0.379 | 1,243.7 | 1,238.7 | +5.0 | Extrapolated |
| 12 ★ | Claude Opus 5.6 xHigh | $3.219 | 1,393.2 | 1,388.8 | +4.4 | Extrapolated |
| 13 | Claude Fable 5.2 Low | $1.848 | 1,354.3 | 1,349.9 | +4.4 | Extrapolated |
| 14 | GPT-6.3 Astra xHigh | $2.051 | 1,359.8 | 1,357.2 | +2.6 | Interpolated |
| 15 | Claude Fable 5.2 Medium | $2.400 | 1,366.9 | 1,368.2 | -1.3 | Extrapolated |
| 16 | Claude Sonnet 5.6 High | $0.985 | 1,304.1 | 1,305.7 | -1.6 | Extrapolated |
| 17 | GPT-6.1 Terra Low | $0.091 | 1,132.7 | 1,138.4 | -5.6 | Extrapolated |
| 18 ★ | **GPT-6.3 Astra Max** | $3.94 | 1,395 | 1,403.0 | -8.0 | Measured |
| 19 ★ | Claude Opus 5.6 Max | $6.256 | 1,425.4 | 1,435.4 | -10.0 | Extrapolated |
| 20 | Gemini Helium High † | $0.446 | 1,239.5 | 1,250.2 | -10.8 | Extrapolated |
| 21 | Claude Sonnet 5.6 xHigh | $1.515 | 1,325.0 | 1,335.9 | -11.0 | Extrapolated |
| 22 ★ | Muse Ember 1.1 High † | $0.044 | 1,076.3 | 1,088.2 | -11.9 | Extrapolated |
| 23 | Gemini 4 Neon Medium | $0.827 | 1,281.5 | 1,293.4 | -12.0 | Extrapolated |
| 24 ★ | Claude Fable 5.2 High | $4.747 | 1,399.9 | 1,416.0 | -16.1 | Extrapolated |
| 25 ★ | Muse Ember 1.1 xHigh † | $0.056 | 1,088.0 | 1,105.2 | -17.2 | Extrapolated |
| 26 ★ | **Muse Ember 1.1 Max** † | $0.06 | 1,091 | 1,109.5 | -18.5 | Measured |
| 27 ★ | Claude Haiku 5.5 Low | $0.044 | 1,067.2 | 1,087.1 | -19.9 | Extrapolated |
| 28 ★ | **GPT-6.1 Terra Medium** | $0.18 | 1,166 | 1,186.5 | -20.5 | Measured |
| 29 | Gemini 4 Carbon Low | $0.931 | 1,280.3 | 1,301.8 | -21.5 | Extrapolated |
| 30 | **Claude Sonnet 5.6 Max** | $2.49 | 1,349 | 1,370.8 | -21.8 | Measured |
| 31 | Gemini 4 Neon High | $1.429 | 1,308.0 | 1,331.8 | -23.9 | Extrapolated |
| 32 | Claude Fable 5.2 xHigh | $6.844 | 1,417.6 | 1,441.7 | -24.1 | Extrapolated |
| 33 | Gemini 4 Carbon Medium | $1.275 | 1,295.5 | 1,323.8 | -28.3 | Extrapolated |
| 34 | Claude Haiku 5.5 Medium | $0.066 | 1,087.6 | 1,116.7 | -29.0 | Extrapolated |
| 35 | **Gemini Helium xHigh** † | $1.12 | 1,284 | 1,314.8 | -30.8 | Measured |
| 36 | GPT-6.1 Terra High | $0.268 | 1,182.3 | 1,214.4 | -32.0 | Interpolated |
| 37 ★ | **Claude Fable 5.2 Max** | $11.09 | 1,441 | 1,475.5 | -34.5 | Measured |
| 38 | **Gemini 4 Carbon High** | $1.83 | 1,313 | 1,349.2 | -36.2 | Measured |
| 39 | **Gemini 4 Neon xHigh** | $2.55 | 1,336 | 1,372.5 | -36.5 | Measured |
| 40 | **Claude Haiku 5.5 High** | $0.11 | 1,112 | 1,152.0 | -40.0 | Measured |
| 41 | GPT-6.2 Sol Low | $0.121 | 1,113.8 | 1,158.5 | -44.7 | Extrapolated |
| 42 | GPT-6.1 Terra xHigh | $0.453 | 1,204.0 | 1,251.3 | -47.3 | Interpolated |
| 43 | Claude Haiku 5.5 xHigh | $0.172 | 1,133.6 | 1,183.2 | -49.7 | Extrapolated |
| 44 | Claude Haiku 5.5 Max | $0.263 | 1,154.3 | 1,213.2 | -59.0 | Extrapolated |
| 45 | GPT-6.2 Sol Medium | $0.303 | 1,158.4 | 1,223.1 | -64.7 | Extrapolated |
| 46 | **GPT-6.1 Terra Max** | $1.01 | 1,237 | 1,307.5 | -70.5 | Measured |
| 47 | GPT-6.2 Sol High | $0.495 | 1,182.1 | 1,257.4 | -75.3 | Extrapolated |
| 48 | GPT-6.2 Sol xHigh | $0.684 | 1,197.8 | 1,280.2 | -82.4 | Extrapolated |
| 49 | **GPT-6.2 Sol Max** | $1.06 | 1,219 | 1,310.9 | -91.9 | Measured |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Anthropic | 20 | -12.0 | -10.5 | +18.4 |
| Google | 11 | -14.3 | -21.5 | +29.3 |
| Muse | 3 | -15.8 | -17.2 | -11.9 |
| OpenAI | 15 | -32.0 | -32.0 | +34.7 |

## Which effort is best for each model?

The dashboard compares each model’s efforts with a line fitted to its own scores and log costs. For nine models there is only one measurement. Every extrapolation from it follows the same straight line, so all efforts of that model **tie** in this comparison. The overall ranking can still distinguish them because it uses the line across all models.

Astra and Terra each have two measured efforts. Their within-model comparisons favor **Astra Low** and **Terra Medium**. Both results depend on the estimates. See `Effort by Model` in the API workbook. The measured-only view hides this section because each model has at most two measurements.

## Inputs and method

1. **Eligibility.** Use [release dates](data/model_releases.csv) and the Arena snapshot date. Include all recent settings from the [December 23 AA workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx). An AA-only comparison previously excluded 12 settings, including Arena measurements of Gemini 4 Carbon High, Claude Haiku 5.5 High and GPT-6.1 Terra Max. All 12 are back.
2. **Measurements.** The [December 28 snapshot](data/agent_arena.csv) records the overall [Agent Arena Index](https://arena.ai/leaderboard/agent) and P50 task cost in USD. It also records the published 95% score intervals, preliminary flags and model page identifiers. Arena’s intervals apply only to measured scores. The API workbook separates score and cost sources.
3. **Effort scaling.** Use one index for both score and cost. The [Artificial Analysis inputs](data/aa_efforts.csv) include exact setting IDs, HLE-Diamond percentage points and total output tokens across the Intelligence Index. Output includes reasoning and answer tokens. The API workbook retains the earlier `AA Composite` and `AA Cost` columns for comparison only.
4. **Value.** A setting is Pareto efficient if no cheaper setting matches its score and no equally priced setting beats it. Fit a [straight line in log cost](frontier.py) to the distinct efficient points. Value is the setting’s Arena score minus that line’s prediction at its cost. Higher is better. Refit for every price tier, provider selection and measured-only view. Search, sorting and the Pareto filter preserve the current ranks.

### How reasoning levels are scaled

Each estimate starts from one or two measurements of **the same model**. The change in the effort index from one setting to another is

```text
0.25 × (new HLE-Diamond − old HLE-Diamond) / 7.527052
+ 0.75 × ln(new output tokens / old output tokens) / 1.043985
```

The [calibration](arena.py) uses 11 settings across five models with multiple measured efforts. Astra and Terra supply four measurements. [Seven more](data/arena_calibration.csv) come from Claude Opus 5.5, Claude Sonnet 5.5 and GPT-6 Luna. These older models only inform calibration. GPT-6.1 Sol lacks the required token counts. All Arena measurements come from December 28.

For each input, subtract the model’s mean and take the population standard deviation of the pooled differences. These are the two denominators above. Fit score and log cost separately against the same index after centering each within its model. Only differences in the index matter. All calculations use unrounded values.

**Interpolation.** For four settings, use the fraction of the index gap between Medium and Max. Apply that fraction to both the score gap and the log cost gap. For example, Astra High is 37.95% of the way from Medium (1,309 at `$0.80`) to Max (1,395 at `$3.94`). Its estimates are **1,341.6** and **`$1.465`**. The same fraction also places its value between its endpoints on any fixed log-cost line.

| Setting | Share of gap | Arena | API cost per task |
| --- | ---: | ---: | ---: |
| Astra High | 37.95% | 1,341.6 | $1.465 |
| Astra xHigh | 59.06% | 1,359.8 | $2.051 |
| Terra High | 23.02% | 1,182.3 | $0.268 |
| Terra xHigh | 53.55% | 1,204.0 | $0.453 |

**Extrapolation.** For 32 settings outside the measured range, use the closest measured endpoint on the index. Add **39.6436 × index change** to its Arena score. Multiply its measured cost by **exp(0.819016 × index change)**. For example, moving from Astra Medium to Low reduces the index by 0.9443. This lowers the score by 37.4 points and multiplies the price by 0.4614. Prompt caching already affects the measured prices.

### How much confidence should you put in the estimates?

We withheld an entire model when fitting the scales and both slopes, then predicted its lowest and highest efforts one at a time from the nearest remaining effort. The `Extrapolation Check` sheet shows all ten cases. The average absolute score error was **20.6 points**. The geometric mean of the larger price divided by the smaller price, comparing predicted and measured cost, was **1.083×**.

For method selection we gave equal weight to absolute score error and absolute log cost error. We divided each mean by the error from copying the nearest measurement (77.4 points and 1.42455 log units). On a scale where copying scores 100 and lower is better, the blend scored **16.11** versus **21.91** for HLE-Diamond alone with its expanded calibration. The 25% and 75% shares describe the inputs. The 50% and 50% shares describe the errors we evaluated.

In a second round of holdouts inside each training set, 25% HLE won all five times among weights spaced 25 percentage points apart. The comparison is exploratory. The ten predictions cover only five models from two providers, most test the same gap in both directions, and we explored multiple predictors on this snapshot. Holding out entire providers favored more weight on HLE. Only Luna has a measured middle effort, so the extrapolation results say little about interpolation. Use the measured-only ranking for comparisons independent of effort estimates.

### Curve fit

The full API line is `1,306.802 + 70.135 × ln(cost per task)`, or 48.6 points per doubling. The measured-only line charges 49.7. Astra Low leads the full ranking between 41.2 and 50.9 points per doubling. Just below this range Opus Low leads, and just above it Helium Low leads.

Holding scores and costs fixed, we also left one model at a time out of the frontier fit and evaluated its efficient settings. The API root mean squared errors were 23.8 for the log-cost line, 19.1 for the S-curve, 50.0 for the saturating curve and 21.2 for the weighted average of curves. We retain the log-cost line to assign a constant charge per doubling within each view.

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

This rebuilds the API and subscription workbooks, three charts and `docs/index.html`. For a new snapshot, update `data/agent_arena.csv`, `data/arena_calibration.csv` and `RESULTS_DATE` in `analyze.py` together. Refresh `data/aa_efforts.csv` from AA profiles using `hleDiamond` in percentage points and `canonicalIntelligenceIndexTokenCount.output`. Update release dates, the raw AA workbook and both reports. A new effort needs an exact match or a measured effort of the same model. The older `aa_score_vs_cost_ranking` outputs, December 15 Arena workbook and intervals, standalone Briefcase CSV and `research/` are historical.
