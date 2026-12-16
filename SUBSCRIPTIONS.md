# Subscription value by effort and monthly tier

The **[December 15, 2026 Agent Arena Index](https://arena.ai/leaderboard/agent)** puts Claude Fable 5.2 (max) first at **1,433**. All **32 active configurations** in the [API analysis](README.md) are from Anthropic, Google or OpenAI and qualify for this comparison at the **1,192.2 Elo** cutoff. Arena measures 13 directly. The other 19 use estimates from the same 50/50 AA-Briefcase model as the API analysis.

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [Subscription workbook](outputs/subscription_model_ranking.xlsx) · [API methodology](README.md)

**Claude Opus 5.5 Max** leads the `$20` tier at +50.9 Elo. **GPT-6.3 Astra xHigh** leads the `$100` and `$200` tiers at +11.3 and +16.0 Elo. Opus Max has a measured price and score. We interpolate Astra xHigh between the measured Medium and Max settings. Its effective price relies on the 3× Astra subsidy assumption below.

## Top three settings per tier

★ marks a Pareto-efficient setting. **Bold** marks measured Arena scores and API costs. All ranks and differences use full precision before rounding for display.

| Tier | Rank | Setting | Cost/task | Arena Elo | Value |
| --- | ---: | --- | ---: | ---: | ---: |
| $20/mo | 1 ★ | **Claude Opus 5.5 Max** | $0.1343 | 1361 | +50.9 |
| $20/mo | 2 ★ | Claude Opus 5.5 xHigh | $0.0768 | 1331.7 | +37.4 |
| $20/mo | 3 | **Gemini 4 Neon xHigh** | $0.0977 | 1331 | +29.9 |
| $100/mo | 1 ★ | GPT-6.3 Astra xHigh | $0.0382 | 1327.1 | +11.3 |
| $100/mo | 2 ★ | Claude Fable 5.2 Medium | $0.1498 | 1377.6 | +9.9 |
| $100/mo | 3 ★ | GPT-6.3 Astra High | $0.0279 | 1310.6 | +6.8 |
| $200/mo | 1 ★ | GPT-6.3 Astra xHigh | $0.0380 | 1327.1 | +16.0 |
| $200/mo | 2 ★ | Gemini 4 Neon High | $0.0296 | 1314.3 | +13.6 |
| $200/mo | 3 ★ | GPT-6.3 Astra High | $0.0277 | 1310.6 | +12.7 |

![Top ten settings by monthly plan](outputs/subscription_tier_comparison.png)

## How to interpret prices

Effective cost per task equals API cost divided by the plan’s subsidy multiple. This assumes full use of the allowance at the SemiAnalysis workload mix. Using less of the plan raises the effective cost. The calculation applies each subsidy once.

Each tier uses the API scores unchanged and refits its own curve to the efficient settings at the new prices. There are 13 efficient settings at `$20`, 10 at `$100` and 14 at `$200`. Changing a subsidy in the [explorer](https://masonpetrosky.github.io/tokenomics/) recalculates prices, Pareto membership and value ranks.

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

![Subscription scores, effective prices and value ranking](outputs/subscription_score_vs_cost_ranking.png)

| Provider | Settings | Mean API value | Mean plan value | Median plan value | Best plan value |
| --- | ---: | ---: | ---: | ---: | ---: |
| Anthropic | 12 | -40.5 | -27.3 | -7.6 | +9.9 |
| OpenAI | 11 | -36.9 | -52.6 | -85.6 | +11.3 |
| Google | 9 | -22.9 | -57.9 | -68.5 | -18.2 |

## Full ranking at $100 per month

Δ is the number of places gained relative to API pricing among these three providers. Value is Arena Elo minus fitted Elo at the effective cost. ★ marks a Pareto-efficient setting. **Bold** marks measured Arena scores and API costs. All ranks and differences use full precision before rounding for display.

| Rank | Δ | API cost | Subsidy | Setting | Cost/task | Arena Elo | Fitted Elo | Value | Score source |
| ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1 ★ | +9 | $2.02 | 52.8× | GPT-6.3 Astra xHigh | $0.0382 | 1327.1 | 1315.7 | +11.3 | Interpolated |
| 2 ★ | +0 | $1.84 | 12.3× | Claude Fable 5.2 Medium | $0.1498 | 1377.6 | 1367.7 | +9.9 | Extrapolated |
| 3 ★ | +3 | $1.47 | 52.8× | GPT-6.3 Astra High | $0.0279 | 1310.6 | 1303.8 | +6.8 | Interpolated |
| 4 ★ | -3 | $1.53 | 12.3× | Claude Fable 5.2 Low | $0.1242 | 1363.8 | 1360.6 | +3.2 | Extrapolated |
| 5 ★ | +4 | $6.44 | 12.3× | Claude Fable 5.2 xHigh | $0.5234 | 1414.3 | 1415.3 | -1.0 | Extrapolated |
| 6 ★ | -2 | $4.10 | 12.3× | Claude Fable 5.2 High | $0.3335 | 1396.9 | 1398.1 | -1.2 | Extrapolated |
| 7 ★ | +8 | $10.99 | 12.3× | **Claude Fable 5.2 Max** | $0.8935 | 1433 | 1435.6 | -2.6 | Observed |
| 8 | +21 | $7.91 | 57.3× | **Claude Opus 5.5 Max** | $0.1380 | 1361 | 1364.6 | -3.6 | Observed |
| 9 ★ | +14 | $4.25 | 52.8× | **GPT-6.3 Astra Max** | $0.0805 | 1340 | 1344.1 | -4.1 | Observed |
| 10 ★ | -5 | $0.80 | 52.8× | **GPT-6.3 Astra Medium** | $0.0152 | 1270 | 1280.6 | -10.6 | Observed |
| 11 ★ | +14 | $4.52 | 57.3× | Claude Opus 5.5 xHigh | $0.0789 | 1331.7 | 1343.3 | -11.7 | Interpolated |
| 12 | -5 | $1.55 | 26.1× | Gemini 4 Neon High | $0.0593 | 1314.3 | 1332.5 | -18.2 | Extrapolated |
| 13 | -1 | $2.55 | 26.1× | **Gemini 4 Neon xHigh** | $0.0977 | 1331 | 1351.5 | -20.5 | Observed |
| 14 | -11 | $0.83 | 26.1× | Gemini 4 Neon Medium | $0.0318 | 1278.9 | 1308.8 | -29.9 | Extrapolated |
| 15 | +13 | $2.44 | 57.3× | **Claude Opus 5.5 High** | $0.0426 | 1281 | 1319.9 | -38.9 | Observed |
| 16 | +16 | $11.74 | 52.8× | GPT-6.3 Astra Persistent | $0.2224 | 1339.5 | 1382.7 | -43.2 | Interpolated |
| 17 | +10 | $1.78 | 57.3× | Claude Opus 5.5 Medium | $0.0310 | 1258.3 | 1307.8 | -49.5 | Extrapolated |
| 18 | +4 | $1.51 | 26.1× | **Gemini 4 Hydrogen xHigh** | $0.0579 | 1267 | 1331.5 | -64.5 | Observed |
| 19 | -1 | $0.93 | 26.1× | Gemini 4 Hydrogen High | $0.0357 | 1244.7 | 1313.2 | -68.5 | Extrapolated |
| 20 | -12 | $0.41 | 26.1× | Gemini 4 Neon Low | $0.0157 | 1210.6 | 1281.9 | -71.4 | Extrapolated |
| 21 | +9 | $2.18 | 42.1× | Claude Sonnet 5.5 xHigh | $0.0518 | 1254.8 | 1327.4 | -72.6 | Interpolated |
| 22 | -5 | $2.22 | 8.7× | **Gemini 4 Carbon High** | $0.2552 | 1310 | 1388.0 | -78.0 | Observed |
| 23 | -9 | $1.91 | 8.7× | Gemini 4 Carbon Medium | $0.2196 | 1302.9 | 1382.3 | -79.4 | Extrapolated |
| 24 | +7 | $4.69 | 42.1× | **Claude Sonnet 5.5 Max** | $0.1114 | 1277 | 1356.5 | -79.5 | Observed |
| 25 | +1 | $1.00 | 42.1× | **Claude Sonnet 5.5 High** | $0.0238 | 1218 | 1297.7 | -79.7 | Observed |
| 26 | -5 | $0.97 | 21.8× | **GPT-6.1 Terra Max** | $0.0445 | 1236 | 1321.6 | -85.6 | Observed |
| 27 | -16 | $0.41 | 21.8× | GPT-6.1 Terra xHigh | $0.0190 | 1202.1 | 1289.2 | -87.1 | Interpolated |
| 28 | -9 | $0.79 | 21.8× | GPT-6.1 Sol xHigh | $0.0362 | 1225.8 | 1313.7 | -87.9 | Interpolated |
| 29 | -13 | $0.65 | 21.8× | GPT-6.1 Sol High | $0.0297 | 1218.1 | 1306.2 | -88.2 | Interpolated |
| 30 | -10 | $2.07 | 8.7× | Gemini 4 Carbon Low | $0.2379 | 1294.6 | 1385.3 | -90.7 | Extrapolated |
| 31 | -18 | $0.44 | 21.8× | **GPT-6.1 Sol Medium** | $0.0202 | 1197 | 1291.5 | -94.5 | Observed |
| 32 | -8 | $1.18 | 21.8× | **GPT-6.1 Sol Max** | $0.0541 | 1234 | 1329.0 | -95.0 | Observed |

The [subscription workbook](outputs/subscription_model_ranking.xlsx) contains full rankings for all three tiers, a comparison sheet and the underlying multipliers. The `Ranking` tab shows `$100` per month. `Ranking 20` and `Ranking 200` show the other plans.

Run `python run_all.py` after following the [setup instructions](README.md#reproduce) to regenerate the subscription workbook, charts and dashboard.
