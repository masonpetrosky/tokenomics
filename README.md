# Tokenomics · Agent Arena quality and cost per task

**GPT-6.3 Astra Medium** is the best value among the 13 settings measured by [Agent Arena](https://arena.ai/leaderboard/agent) on **December 28, 2026**. It scores **1,309** for **`$0.80` per task**, 34.1 points above the line fitted to measured settings. **Claude Fable 5.2 Max** has the highest score at 1,441 for `$11.09`.

[All 49 settings](https://masonpetrosky.github.io/tokenomics/) · [Measured only](https://masonpetrosky.github.io/tokenomics/?measured=1) · [API workbook](outputs/arena_score_vs_cost_ranking.xlsx) · [Subscription results](SUBSCRIPTIONS.md)

**Claude Sonnet 5.6 Medium** leads when estimates are included. Its 1,279.7 points and `$0.358` per task are both extrapolated from Sonnet Max. That puts it 47.8 points above the full line, 5.9 ahead of Sonnet High. The gap is small compared with the [errors when predicting a missing effort](#how-much-confidence-should-you-put-in-the-estimates).

## Measured only

Arena reports the overall Agent Arena Index and median cost per task. We match the exact model version and reasoning effort, preserve both numbers, and fit this view to the eight efficient measured settings. The same setting can have a different value or rank when the comparison set changes. For example, in the full ranking, the estimate for Sonnet High beats Astra Medium on both score and cost. Astra Medium ranks seventh there.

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

The [explorer](https://masonpetrosky.github.io/tokenomics/) includes 11 models released less than three months before the Arena snapshot. Of the 49 settings, 13 are measured, four are interpolated and 32 are extrapolated. All 23 efficient settings appear with a star. The [workbook](outputs/arena_score_vs_cost_ranking.xlsx) also lists them in price order.

![Agent Arena scores and cost per task, with measured settings marked by diamonds](outputs/arena_score_vs_cost_ranking.png)

| Rank | Setting | $/task | Arena | Fitted | Value | Source |
| ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 ★ | Claude Sonnet 5.6 Medium | $0.358 | 1,279.7 | 1,231.9 | +47.8 | Extrapolated |
| 2 ★ | Claude Sonnet 5.6 High | $0.615 | 1,314.4 | 1,272.5 | +41.9 | Extrapolated |
| 3 ★ | Claude Sonnet 5.6 Low | $0.285 | 1,255.8 | 1,214.9 | +40.9 | Extrapolated |
| 4 ★ | Claude Fable 5.2 Medium | $1.949 | 1,388.2 | 1,358.8 | +29.4 | Extrapolated |
| 5 ★ | Claude Sonnet 5.6 xHigh | $1.079 | 1,336.8 | 1,314.6 | +22.2 | Extrapolated |
| 6 ★ | Claude Opus 5.6 Low | $1.719 | 1,366.5 | 1,349.4 | +17.1 | Extrapolated |
| 7 | **GPT-6.3 Astra Medium** | $0.80 | 1,309 | 1,292.2 | +16.8 | Measured |
| 8 ★ | Claude Fable 5.2 Low | $1.642 | 1,361.0 | 1,346.0 | +15.0 | Extrapolated |
| 9 ★ | Claude Haiku 5.5 Low | $0.031 | 1,060.7 | 1,047.9 | +12.8 | Extrapolated |
| 10 ★ | Claude Opus 5.6 Medium | $1.921 | 1,368.8 | 1,357.8 | +11.0 | Extrapolated |
| 11 ★ | GPT-6.3 Astra High | $1.389 | 1,344.3 | 1,333.5 | +10.8 | Interpolated |
| 12 | **Claude Opus 5.6 High** | $2.45 | 1,380 | 1,376.0 | +4.0 | Measured |
| 13 | GPT-6.3 Astra xHigh | $1.882 | 1,356.9 | 1,356.2 | +0.6 | Interpolated |
| 14 ★ | Muse Ember 1.1 High † | $0.042 | 1,070.2 | 1,071.9 | -1.7 | Extrapolated |
| 15 ★ | Claude Fable 5.2 High | $4.090 | 1,411.9 | 1,414.3 | -2.5 | Extrapolated |
| 16 ★ | Muse Ember 1.1 xHigh † | $0.052 | 1,082.3 | 1,087.7 | -5.4 | Extrapolated |
| 17 ★ | **Muse Ember 1.1 Max** † | $0.06 | 1,091 | 1,098.2 | -7.2 | Measured |
| 18 ★ | **GPT-6.1 Terra Medium** | $0.18 | 1,166 | 1,180.5 | -14.5 | Measured |
| 19 | Gemini 4 Neon High | $1.333 | 1,315.5 | 1,330.4 | -14.8 | Extrapolated |
| 20 ★ | GPT-6.1 Terra Low | $0.086 | 1,110.2 | 1,125.4 | -15.3 | Extrapolated |
| 21 | Claude Haiku 5.5 Medium | $0.066 | 1,088.9 | 1,105.1 | -16.1 | Extrapolated |
| 22 ★ | **GPT-6.3 Astra Max** | $3.94 | 1,395 | 1,411.5 | -16.5 | Measured |
| 23 | Gemini Helium High † | $0.508 | 1,240.6 | 1,258.1 | -17.5 | Extrapolated |
| 24 | Gemini 4 Neon Medium | $0.709 | 1,265.5 | 1,283.1 | -17.6 | Extrapolated |
| 25 | Claude Opus 5.6 xHigh | $3.545 | 1,385.7 | 1,403.6 | -17.9 | Extrapolated |
| 26 | Gemini 4 Carbon Medium | $1.362 | 1,309.5 | 1,332.0 | -22.5 | Extrapolated |
| 27 ★ | Claude Fable 5.2 xHigh | $6.469 | 1,425.2 | 1,448.6 | -23.5 | Extrapolated |
| 28 ★ | GPT-6.1 Terra High | $0.270 | 1,186.5 | 1,210.9 | -24.4 | Interpolated |
| 29 ★ | Gemini Helium Medium † | $0.229 | 1,173.1 | 1,198.4 | -25.4 | Extrapolated |
| 30 | **Claude Sonnet 5.6 Max** | $2.49 | 1,349 | 1,377.2 | -28.2 | Measured |
| 31 | Gemini Helium Low † | $0.072 | 1,082.3 | 1,111.4 | -29.2 | Extrapolated |
| 32 ★ | **Claude Haiku 5.5 High** | $0.11 | 1,112 | 1,143.6 | -31.6 | Measured |
| 33 ★ | Claude Haiku 5.5 xHigh | $0.166 | 1,141.6 | 1,174.6 | -33.0 | Extrapolated |
| 34 | **Gemini Helium xHigh** † | $1.12 | 1,284 | 1,317.4 | -33.4 | Measured |
| 35 | GPT-6.3 Astra Low | $0.355 | 1,192.5 | 1,231.4 | -38.9 | Extrapolated |
| 36 | GPT-6.1 Terra xHigh | $0.410 | 1,202.9 | 1,242.1 | -39.2 | Interpolated |
| 37 | **Gemini 4 Carbon High** | $1.83 | 1,313 | 1,354.1 | -41.1 | Measured |
| 38 | **Gemini 4 Neon xHigh** | $2.55 | 1,336 | 1,378.9 | -42.9 | Measured |
| 39 | Gemini 4 Neon Low | $0.358 | 1,188.7 | 1,232.0 | -43.4 | Extrapolated |
| 40 | Claude Haiku 5.5 Max | $0.270 | 1,163.3 | 1,210.8 | -47.5 | Extrapolated |
| 41 ★ | **Claude Fable 5.2 Max** | $11.09 | 1,441 | 1,489.0 | -48.0 | Measured |
| 42 | Gemini 4 Carbon Low | $1.412 | 1,282.5 | 1,334.7 | -52.2 | Extrapolated |
| 43 | GPT-6.2 Sol Medium | $0.401 | 1,178.2 | 1,240.5 | -62.3 | Extrapolated |
| 44 | Claude Opus 5.6 Max | $9.673 | 1,415.1 | 1,478.8 | -63.6 | Extrapolated |
| 45 | GPT-6.2 Sol High | $0.548 | 1,197.5 | 1,263.8 | -66.2 | Extrapolated |
| 46 | **GPT-6.1 Terra Max** | $1.01 | 1,237 | 1,309.6 | -72.6 | Measured |
| 47 | GPT-6.2 Sol xHigh | $0.676 | 1,199.7 | 1,279.6 | -79.9 | Extrapolated |
| 48 | GPT-6.2 Sol Low | $0.209 | 1,105.1 | 1,191.5 | -86.4 | Extrapolated |
| 49 | **GPT-6.2 Sol Max** | $1.06 | 1,219 | 1,313.2 | -94.2 | Measured |

### Results by provider

| Provider | Settings | Mean value | Median value | Best value |
| --- | ---: | ---: | ---: | ---: |
| Anthropic | 20 | -3.5 | +0.8 | +47.8 |
| Muse | 3 | -4.8 | -5.4 | -1.7 |
| Google | 11 | -30.9 | -29.2 | -14.8 |
| OpenAI | 15 | -38.8 | -38.9 | +16.8 |

## Which effort is best for each model?

Each row compares one model’s efforts with a line fitted to **all of its own settings**. The columns show Arena points above or below that line. The last column gives the fitted gain for doubling the price. A dash means the workbook has no result for that effort. Every row relies on estimates because no model has three measured efforts. The explorer hides this section in the measured-only view.

| Model | Best effort | Low | Medium | High | xHigh | Max | Points per doubling |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Sonnet 5.6 | High | -13.4 | +0.9 | **+12.7** | +11.4 | -11.6 | 29.2 |
| Claude Fable 5.2 | Medium | -11.3 | **+9.4** | +4.9 | +0.8 | -3.8 | 26.3 |
| Claude Opus 5.6 | High | -0.5 | -1.3 | **+3.2** | -1.4 | +0.0 | 19.3 |
| GPT-6.3 Astra | Medium | -24.5 | **+25.4** | +15.4 | +3.1 | -19.4 | 56.9 |
| Claude Haiku 5.5 | Low | **+4.4** | -4.2 | -6.0 | +3.7 | +2.1 | 33.4 |
| Muse Ember 1.1 | Max | — | — | +0.1 | -0.2 | **+0.1** | 40.8 |
| GPT-6.1 Terra | High | -10.9 | +7.9 | **+7.9** | +3.3 | -8.1 | 34.9 |
| Gemini 4 Neon | High | -12.9 | +12.3 | **+14.6** | -14.1 | — | 52.5 |
| Gemini Helium | High | -3.1 | +0.9 | **+8.9** | -6.7 | — | 51.8 |
| Gemini 4 Carbon | Medium | -15.4 | **+13.5** | +1.9 | — | — | 35.5 |
| GPT-6.2 Sol | Medium | -13.3 | **+14.3** | +12.0 | -0.5 | -12.5 | 48.2 |

Sonnet High leads within Sonnet, while Medium leads across all settings. The overall line requires a larger score gain to justify the extra cost of High. A plan’s subsidy divides the price of every effort of a model equally, so it preserves this within-model comparison.

## Inputs and method

1. **Eligibility.** Use [release dates](data/model_releases.csv) and the Arena snapshot date. Include all recent settings from the [December 23 AA workbook](data/Artificial%20Analysis%20Benchmark%20by%20Benchmark.xlsx). An AA-only comparison previously excluded 12 settings, including Arena measurements of Gemini 4 Carbon High, Claude Haiku 5.5 High and GPT-6.1 Terra Max. All 12 are back.
2. **Measurements.** The [December 28 snapshot](data/agent_arena.csv) records the overall [Agent Arena Index](https://arena.ai/leaderboard/agent) and P50 task cost in USD. It also records the published 95% score intervals, preliminary flags and model page identifiers. Arena’s intervals apply only to measured scores. The API workbook separates score and cost sources.
3. **Effort scaling.** Use the existing nine-benchmark [Artificial Analysis](https://artificialanalysis.ai/evaluations) composite to measure quality differences **within** a model. Use the total cost to run those benchmarks to measure relative price changes. Every estimate starts from a direct measurement of the same model.
4. **Value.** A setting is Pareto efficient if no cheaper setting matches its score and no equally priced setting beats it. Fit a [straight line in log cost](frontier.py) to the distinct efficient points. Value is the setting’s Arena score minus that line’s prediction at its cost. Higher is better. Refit for every price tier, provider selection and measured-only view. Search, sorting and the Pareto filter preserve the current ranks.

### How reasoning levels are scaled

We retain the previous composite’s reference group of 37 settings to keep its means and weights unchanged. A reference setting survives if no competitor matches or beats all nine scores at equal or lower total cost with at least one strict improvement. For each of the 49 settings, divide each raw score by its reference mean, then take the weighted average. Each weight is the benchmark’s share of total reference cost. The build reads the raw `Score` and `Total Cost` sheets. The source workbook’s own `Final` tab averages over all 49 rows. The API workbook’s `AA Composite` column gives the values used here.

| Benchmark | Weight | Mean score | Mean run cost |
| --- | ---: | ---: | ---: |
| AA-Briefcase v1.1 | 20.0% | 1,535.8 | $554.93 |
| FrontierCode-AA 2.0 | 19.4% | 40.7 | $536.27 |
| Terminal-Bench-Science 0.1 | 17.3% | 54.6 | $479.06 |
| FrontierPhysics | 14.7% | 18.7 | $408.07 |
| HLE-Diamond | 10.1% | 57.1 | $279.04 |
| Terminal-Bench 4.1 | 9.2% | 53.8 | $255.10 |
| AA-Omniscience v1.1 | 4.3% | 46.3 | $119.37 |
| AutomationBench-AA v1.5 | 3.3% | 72.5 | $92.42 |
| GDP.pdf v1.1 | 1.6% | 42.1 | $45.68 |

**Interpolation.** GPT-6.3 Astra and GPT-6.1 Terra have Medium and Max measurements. High and xHigh fall between them on both predictors. Interpolate scores in proportion to the AA composite gap and interpolate log task cost in proportion to the log AA cost gap. For example, Astra High covers 41.0% of the composite gap from Medium (1.1271) to Max (1.3377). That gives **1,344.3** between Arena’s 1,309 and 1,395. Its estimated cost is `$1.389`.

**Extrapolation.** Outside the measured range, [start at the nearest measured endpoint](arena.py). Fit the two slopes by least squares after centering each predictor and outcome within each model. This removes differences in level between models. Only Astra and Terra have more than one measurement and contribute to the slopes.

- Add **281.205 × the change in AA composite** to the anchor’s Arena score. A change of 0.10 corresponds to 28.1 Arena points.
- Multiply the anchor’s task cost by **(target AA cost / anchor AA cost) raised to 0.85104**. The cost calculation already reflects prompt caching.

### How much confidence should you put in the estimates?

The two measured Medium-to-Max gaps imply different conversions, 224.7 points per composite unit for Terra and 408.4 for Astra. The `Extrapolation Check` sheet predicts each Max from its Medium using only the other model’s slopes.

| Withheld setting | Measured | Predicted | Error | Measured $/task | Predicted $/task |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.1 Terra Max | 1,237 | 1,295.0 | +58.0 | $1.01 | $0.75 |
| GPT-6.3 Astra Max | 1,395 | 1,356.3 | -38.7 | $3.94 | $5.47 |

Two checks cannot establish an error distribution. Calibrating both slopes on Astra alone moves the API lead to Sonnet High. Using Terra alone leaves Sonnet Medium first. Treat the exact order of unmeasured efforts as tentative. The measured-only ranking is independent of those conversions.

### Curve fit

The full API line is `1,308.869 + 74.863 × ln(cost per task)`, or 51.9 points per doubling. The measured-only line charges 49.7. For the full ranking, Sonnet Medium leads if each doubling costs between 44.3 and 61.8 points. Below that range Fable Medium takes the lead first, and above it Haiku Low leads.

Holding the scores and costs fixed, we also left one model at a time out of the frontier fit and evaluated the missing model’s efficient settings. The API root mean squared error was 29.1 points for the line, 29.8 for the S-curve and 75.1 for the saturating curve. This checks the shape of the price line. The separate extrapolation check above tests effort scaling.

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

This rebuilds the API and subscription workbooks, three charts and `docs/index.html`. For a new snapshot, update `data/agent_arena.csv` and `RESULTS_DATE` in `analyze.py` together, maintain release dates and the raw AA sheets, then refresh both reports. A new effort needs an exact match or a measured effort of the same model. The older `aa_score_vs_cost_ranking` outputs, December 15 Arena workbook and intervals, standalone Briefcase CSV and `research/` are historical.
