# Subscription value by effort and monthly tier

The **[December 15, 2026 Agent Arena Index](https://arena.ai/leaderboard/agent)** puts Claude Fable 5.2 (max) first at **1,433**. All **32 active configurations** in the [API analysis](README.md) are from Anthropic, Google or OpenAI and qualify for this comparison at the **1,192.2 Elo** cutoff. Arena measures 13 directly. The other 19 use estimates from the same 50/50 AA-Briefcase model as the API analysis.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

**Claude Opus 5.5 Max** leads the `$20` tier at +30.6 Elo. **GPT-6.3 Astra xHigh** leads the `$100` and `$200` tiers at +17.4 and +16.8. Its score and cost are interpolated between measured Medium and Max settings. The estimate assumes the same threefold subsidy increase over GPT-6.2 Astra as in the previous analysis. The ranges for the leading settings overlap at every tier.

| Tier | Setting | Effective cost | Value | 95% range | Ordered Pareto | Unconstrained Pareto |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| $20/mo | Claude Opus 5.5 Max | $0.1343 | +30.6 | [-2.5, +59.9] | 68.4% | 60.8% |
| $20/mo | GPT-6.3 Astra xHigh | $0.0896 | +22.3 | [-25.9, +65.2] | 46.4% | 48.1% |
| $20/mo | Gemini 4 Neon xHigh | $0.0977 | +19.9 | [-4.7, +44.1] | 32.2% | 29.0% |
| $100/mo | GPT-6.3 Astra xHigh | $0.0382 | +17.4 | [-17.2, +54.1] | 77.5% | 78.9% |
| $100/mo | GPT-6.3 Astra High | $0.0279 | +11.9 | [-21.8, +49.4] | 92.3% | 91.5% |
| $100/mo | Claude Fable 5.2 Medium | $0.1498 | +4.6 | [-43.2, +41.2] | 57.6% | 56.9% |
| $200/mo | GPT-6.3 Astra xHigh | $0.0380 | +16.8 | [-31.3, +57.4] | 63.1% | 63.4% |
| $200/mo | GPT-6.3 Astra High | $0.0277 | +11.7 | [-37.5, +53.0] | 69.7% | 68.9% |
| $200/mo | Gemini 4 Neon High | $0.0296 | +8.4 | [-29.3, +39.2] | 61.5% | 61.6% |

![Tier comparison across the three plans](outputs/subscription_tier_comparison.png)

## How to interpret subscription costs

The effective per-task price is the API price divided by the plan’s subsidy multiple. This assumes full use of the monthly allowance at the SemiAnalysis workload mix. Lower usage increases the effective cost. The model applies each multiplier once and keeps it fixed across simulations.

We reuse the same **10,000 quality and API cost draws** as the [API analysis](README.md). Each tier gets its own Pareto set and fitted curve. We allow quality to rise or tie from Low through Max and incorporate Arena’s reported measurement uncertainty. The alternate view removes the order constraint while retaining the same inputs and costs. The `Effort Sensitivity` sheet compares both scenarios at each tier. The 95% ranges exclude uncertainty about subsidy levels and utilization.

### SemiAnalysis subsidy multiples and the 3× Astra assumption

The [subsidy workbook](data/subscription_subsidies.xlsx) expresses the API value of each monthly allowance as a multiple of the plan price.

| Provider | Model Family | `$20/mo` Tier | `$100/mo` Tier | `$200/mo` Tier | Reference |
| --- | --- | ---: | ---: | ---: | --- |
| **Anthropic** | `Claude Opus 5.5` | **58.9×** (`$1.2K`) | **57.3×** (`$5.7K`) | **58.6×** (`$11.7K`) | Pro / Max / Ultra |
| **Anthropic** | `Claude Fable 5.2` | 1.0× *(not included)* | **12.3×** (`$1.2K`) | **12.3×** (`$2.5K`) | Max / Ultra |
| **Anthropic** | `Claude Sonnet 5.5` | **41.9×** (`$837`) | **42.1×** (`$4.2K`) | **42.7×** (`$8.5K`) | Pro / Max / Ultra |
| **Google AI** | `Gemini 4 Neon` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Hydrogen` | **26.1×** (`$521`) | **26.1×** (`$2.6K`) | **52.2×** (`$10.4K`) | Pro / Ultra 5x / Ultra 20x |
| **Google AI** | `Gemini 4 Carbon` | **8.7×** (`$174`) | **8.7×** (`$869`) | **17.4×** (`$3.5K`) | Pro / Ultra 5x / Ultra 20x |
| **OpenAI** | `GPT-6.3 Astra` | **22.5×** (`$450`) | **52.8×** (`$5.3K`) | **53.1×** (`$10.6K`) | `3× GPT-6.2 Astra` (Plus Work/Codex / Pro 100 / Pro 200) |
| **OpenAI** | `GPT-6.1 Sol` & `GPT-6.1 Terra` | **9.3×** (`$186`) | **21.8×** (`$2.2K`) | **22.4×** (`$4.5K`) | Plus / Pro 100 / Pro 200 |

Fable 5.2 uses API pricing at the `$20` tier. For Astra on Plus in Work/Codex, the `$20` estimate scales Pro 100 by the GPT-6.2 Sol ratio (9.3 / 21.8) and applies the 3× update. The inputs are in the [subsidy workbook](data/subscription_subsidies.xlsx).

## Results at $100 per month

The point frontier has 10 settings. Simulations average 8.6 efficient settings and 19.7 Elo RMSE. At `$20` and `$200`, the averages are 10.9 and 9.6 settings respectively.

![Subscription value versus effective cost at $100 per month](outputs/subscription_score_vs_cost_ranking.png)

| Provider | Settings | Mean API value | Mean subscription value | Median subscription value | Best subscription value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Anthropic | 12 | -48.9 | -31.2 | -19.1 | +4.6 |
| OpenAI | 11 | -44.7 | -48.8 | -82.6 | +17.4 |
| Google | 9 | -34.2 | -60.5 | -67.8 | -20.0 |

## Full ranking at $100 per month

Δ is the number of places gained relative to the API ranking among the same three providers. ★ marks the point-estimate Pareto frontier. **Bold settings** have measured scores and costs. The 95% range describes simulated value. The cheaper-tie column counts draws with an equally good alternative at a lower cost. Rounding happens after ranking.

| Rank | Δ | API | Subsidy | Setting | Cost/task | Arena Elo | Mean quality | Frontier | Value | 95% range | Pareto % | Cheaper tie | Source |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 ★ | +6 | $2.02 | 52.8× | GPT-6.3 Astra xHigh | $0.0382 | 1327.1 | 1331.2 | 1313.8 | +17.4 | [-17.2, +54.1] | 77.5% | 18.8% | Interpolated |
| 2 ★ | +3 | $1.47 | 52.8× | GPT-6.3 Astra High | $0.0279 | 1310.6 | 1312.4 | 1300.4 | +11.9 | [-21.8, +49.4] | 92.3% | 1.6% | Interpolated |
| 3 ★ | -2 | $1.84 | 12.3× | Claude Fable 5.2 Medium | $0.1498 | 1377.6 | 1376.1 | 1371.5 | +4.6 | [-43.2, +41.2] | 57.6% | 22.4% | Extrapolated |
| 4 ★ | +16 | $4.25 | 52.8× | **GPT-6.3 Astra Max** | $0.0805 | 1340.0 | 1346.6 | 1345.3 | +1.3 | [-36.5, +35.0] | 62.8% | 25.8% | Observed |
| 5 ★ | -3 | $1.53 | 12.3× | Claude Fable 5.2 Low | $0.1242 | 1363.8 | 1359.6 | 1363.5 | -3.9 | [-56.1, +39.0] | 53.1% | 2.5% | Extrapolated |
| 6 ★ | +0 | $0.80 | 52.8× | **GPT-6.3 Astra Medium** | $0.0152 | 1270.0 | 1267.3 | 1274.5 | -7.2 | [-38.6, +24.2] | 98.4% | 0.0% | Observed |
| 7 ★ | -4 | $4.10 | 12.3× | Claude Fable 5.2 High | $0.3335 | 1396.9 | 1395.0 | 1405.5 | -10.5 | [-51.0, +16.2] | 69.4% | 19.1% | Extrapolated |
| 8 ★ | +1 | $6.44 | 12.3× | Claude Fable 5.2 xHigh | $0.5234 | 1414.3 | 1412.4 | 1424.7 | -12.3 | [-51.3, +10.5] | 75.0% | 21.3% | Extrapolated |
| 9 ★ | +4 | $10.99 | 12.3× | **Claude Fable 5.2 Max** | $0.8935 | 1433.0 | 1432.7 | 1447.6 | -14.9 | [-63.1, +13.1] | 81.4% | 18.4% | Observed |
| 10 | +19 | $7.91 | 57.3× | **Claude Opus 5.5 Max** | $0.1380 | 1361.0 | 1351.0 | 1368.2 | -17.2 | [-56.2, +15.0] | 26.6% | 7.7% | Observed |
| 11 | -3 | $1.55 | 26.1× | Gemini 4 Neon High | $0.0593 | 1314.3 | 1312.2 | 1332.2 | -20.0 | [-70.6, +19.2] | 24.4% | 5.1% | Extrapolated |
| 12 ★ | +16 | $4.52 | 57.3× | Claude Opus 5.5 xHigh | $0.0789 | 1331.7 | 1323.4 | 1344.5 | -21.1 | [-68.1, +20.4] | 24.8% | 1.6% | Interpolated |
| 13 | -1 | $2.55 | 26.1× | **Gemini 4 Neon xHigh** | $0.0977 | 1331.0 | 1331.2 | 1353.5 | -22.3 | [-56.7, +7.3] | 14.0% | 20.8% | Observed |
| 14 | -10 | $0.83 | 26.1× | Gemini 4 Neon Medium | $0.0318 | 1278.9 | 1277.7 | 1305.7 | -28.0 | [-87.8, +19.9] | 25.4% | 0.2% | Extrapolated |
| 15 | +11 | $2.44 | 57.3× | **Claude Opus 5.5 High** | $0.0426 | 1281.0 | 1283.8 | 1318.3 | -34.5 | [-66.3, -6.1] | 1.7% | 25.4% | Observed |
| 16 | +8 | $1.78 | 57.3× | Claude Opus 5.5 Medium | $0.0310 | 1258.3 | 1267.6 | 1304.8 | -37.2 | [-87.3, +2.6] | 15.9% | 0.5% | Extrapolated |
| 17 | +14 | $11.74 | 52.8× | GPT-6.3 Astra Persistent | $0.2224 | 1339.5 | 1348.0 | 1388.7 | -40.6 | [-101.2, +6.9] | 15.5% | 0.0% | Interpolated |
| 18 | +4 | $1.51 | 26.1× | **Gemini 4 Hydrogen xHigh** | $0.0579 | 1267.0 | 1266.8 | 1331.3 | -64.5 | [-95.9, -35.6] | 0.0% | 13.8% | Observed |
| 19 | -9 | $0.41 | 26.1× | Gemini 4 Neon Low | $0.0157 | 1210.6 | 1207.7 | 1275.5 | -67.8 | [-146.6, -6.5] | 43.2% | 0.0% | Extrapolated |
| 20 | -2 | $0.93 | 26.1× | Gemini 4 Hydrogen High | $0.0357 | 1244.7 | 1242.8 | 1310.9 | -68.1 | [-120.7, -21.6] | 1.2% | 0.0% | Extrapolated |
| 21 | +9 | $2.18 | 42.1× | Claude Sonnet 5.5 xHigh | $0.0518 | 1254.8 | 1255.3 | 1326.6 | -71.3 | [-119.4, -23.6] | 0.1% | 2.3% | Interpolated |
| 22 | +5 | $1.00 | 42.1× | **Claude Sonnet 5.5 High** | $0.0238 | 1218.0 | 1216.8 | 1293.5 | -76.8 | [-118.9, -38.1] | 0.2% | 0.0% | Observed |
| 23 | +9 | $4.69 | 42.1× | **Claude Sonnet 5.5 Max** | $0.1114 | 1277.0 | 1279.6 | 1359.1 | -79.5 | [-123.5, -38.1] | 0.0% | 12.2% | Observed |
| 24 | -5 | $0.79 | 21.8× | GPT-6.1 Sol xHigh | $0.0362 | 1225.8 | 1228.8 | 1311.4 | -82.6 | [-122.3, -46.1] | 0.1% | 31.8% | Interpolated |
| 25 | -14 | $0.41 | 21.8× | GPT-6.1 Terra xHigh | $0.0190 | 1202.1 | 1200.8 | 1284.0 | -83.3 | [-131.6, -34.1] | 3.4% | 0.0% | Interpolated |
| 26 | -10 | $2.22 | 8.7× | **Gemini 4 Carbon High** | $0.2552 | 1310.0 | 1309.9 | 1394.3 | -84.4 | [-124.6, -55.2] | 0.0% | 34.7% | Observed |
| 27 | -10 | $0.65 | 21.8× | GPT-6.1 Sol High | $0.0297 | 1218.1 | 1218.0 | 1302.9 | -85.0 | [-127.8, -43.8] | 0.1% | 12.4% | Interpolated |
| 28 | -5 | $0.97 | 21.8× | **GPT-6.1 Terra Max** | $0.0445 | 1236.0 | 1234.6 | 1320.2 | -85.5 | [-116.3, -57.3] | 0.0% | 2.6% | Observed |
| 29 | -14 | $1.91 | 8.7× | Gemini 4 Carbon Medium | $0.2196 | 1302.9 | 1299.6 | 1387.9 | -88.3 | [-138.0, -51.5] | 0.0% | 17.2% | Extrapolated |
| 30 | -16 | $0.44 | 21.8× | **GPT-6.1 Sol Medium** | $0.0202 | 1197.0 | 1195.0 | 1286.6 | -91.6 | [-128.7, -58.1] | 0.0% | 0.0% | Observed |
| 31 | -6 | $1.18 | 21.8× | **GPT-6.1 Sol Max** | $0.0541 | 1234.0 | 1236.6 | 1328.5 | -91.9 | [-121.9, -64.1] | 0.0% | 44.6% | Observed |
| 32 | -11 | $2.07 | 8.7× | Gemini 4 Carbon Low | $0.2379 | 1294.6 | 1290.1 | 1391.4 | -101.3 | [-156.0, -59.2] | 0.0% | 30.6% | Extrapolated |

Run `python run_all.py` after following the [setup instructions](README.md#reproduce) to regenerate the subscription workbook, charts and dashboard.
