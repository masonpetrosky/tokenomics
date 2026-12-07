# Subscription Tokenomics: ChatGPT vs. Claude vs. Gemini

A companion analysis to the [API-cost study](README.md) evaluating **peak accessible Arena intelligence**, **usage capacity scaling**, **bundled perks**, and **API break-even workloads** across all 15 public consumer subscription tiers (12 paid + 3 free) from **OpenAI (ChatGPT)**, **Anthropic (Claude)**, and **Google (Gemini)** as of December 2026.

![Peak Arena Score vs. Monthly Subscription Price](outputs/subscription_score_vs_price.png)

## Summary

Fitting a parsimonious **Semi-Log Expected Curve** across the 12 paid consumer plans (`$4.99` to `$500/month`) gives:

$$\widehat{\text{Peak Arena Score}} = 1182.4 + 29.15 \times \ln(\text{Monthly Price})$$

- **Fit Diagnostics:** $R^2 = 0.233$, $\text{RMSE} = 74.0$ Elo, slope $= +20.2$ Elo per $2\times$ increase in monthly price.
- **Why $R^2$ is much lower than for API pricing ($0.233$ vs. $0.620$):** Unlike API pricing—where cost scales directly with model intelligence and reasoning effort—consumer subscriptions above `$100/month` (`$200`–`$500`) **do not unlock smarter models**. Instead, higher tiers sell **usage capacity multipliers** (`5×`–`25×`), **removal of 5-hour session lockouts**, **bundled API credits**, **cloud storage**, and **inference speed**.

### Key Takeaways

1. **The Paid Intelligence Pareto Frontier Has Only 4 Plans — None from OpenAI:**
   - **Budget (`$4.99`):** `Google AI Plus` (`Gemini 4 Hydrogen xhigh`, `1262` Elo, `+32.7` above expected) beats `ChatGPT Go` (`$8`, `1100` Elo) by `+162` Elo for `$3/month` less.
   - **Flagship Consumer (`$19.99–$20`):** `Google AI Pro` (`$19.99`, `Gemini 4 Neon xhigh`, `1314` Elo, `+44.2`) and `Claude Pro` (`$20`, `Claude Opus 5.5 max`, `1348` Elo, `+78.2`) both sit on the frontier, ahead of `ChatGPT Plus` (`$20`, `GPT-6.1 Sol max`, `1238` Elo, `-31.8`).
   - **Frontier Power Tier (`$100`):** `Claude Max` (`$100`, `Claude Fable 5.2 max`, `1435` Elo, `+118.3`) is the #1 value residual across all paid plans, outperforming `Google AI Ultra 5x` (`$99.99`, `1314` Elo) by `+121` Elo and `ChatGPT Pro 100` (`$100`, `GPT-6 Astra max`, `1282` Elo) by `+153` Elo.
2. **Above `$100/month`, You Are Buying Capacity & Perks, Not Intelligence:**
   - `Claude Ultra ($200)`, `Google AI Ultra 20x ($199.99)`, `ChatGPT Pro 200 ($200)`, and `ChatGPT Pro 500 ($500)` deliver the exact same peak Arena Score as their `$100` counterparts.
   - On **cost per 1× `$20`-tier capacity unit**, `Google AI Ultra 20x` is the only high-tier volume discount (`$10.00` per Pro-unit, **50% cheaper per unit** than `Google AI Pro` and `Ultra 5x`).
   - Meanwhile, **Claude Max/Ultra** (`$100`/`$200`) and **ChatGPT Pro 100/200/500** (`$100`/`$200`/`$500`) bundle **100% of the subscription fee back in monthly API credits**, making the chat/agent UI effectively free for developers who already spend that amount on API workloads.
3. **Subscriptions Heavily Subsidize Frontier Usage vs. Raw API Rates:**
   - Using the Arena benchmark API costs from [`outputs/arena_score_vs_cost_ranking.csv`](outputs/arena_score_vs_cost_ranking.csv), `Claude Pro ($20)` breaks even at just **2.3** `Opus 5.5 (max)` benchmark-equivalent workloads per month; `Claude Max ($100)` breaks even at **5.6** `Fable 5.2 (max)` workloads (or **35.6** at `Fable 5.2 medium`); `Google AI Pro ($19.99)` breaks even at **7.0** `Neon (xhigh)` workloads; and `ChatGPT Pro 100 ($100)` breaks even at **10.9** `GPT-6 Astra (max)` workloads.
4. **Free Tiers (`$0/month`):** `Gemini Free` (`Gemini 4 Hydrogen high`, `1244` Elo) leads free intelligence, followed by `Claude Free` (`Claude Sonnet 5.5 high`, `1190` Elo) and `ChatGPT Free` (`GPT-6 Luna medium`, `1061` Elo).

---

## Paid Subscription Ranking (by Score Above Expected)

Full structured output is saved in [`outputs/subscription_value_ranking.csv`](outputs/subscription_value_ranking.csv).

| Rank | Provider | Plan | Price/mo | Peak Model (Effort) | Peak Arena Score | Expected Score | Score Above Expected | Paid Pareto |
| ---: | --- | --- | ---: | --- | ---: | ---: | ---: | --- |
| 1 | **Anthropic** | **Claude Max** | $100.00 | Claude Fable 5.2 (`max`) | 1435 | 1316.7 | **+118.3** | Yes |
| 2 | **Anthropic** | **Claude Ultra** | $200.00 | Claude Fable 5.2 (`max`) | 1435 | 1336.9 | **+98.1** | |
| 3 | **Anthropic** | **Claude Pro** | $20.00 | Claude Opus 5.5 (`max`) | 1348 | 1269.8 | **+78.2** | Yes |
| 4 | **Google** | **Google AI Pro** | $19.99 | Gemini 4 Neon (`xhigh`) | 1314 | 1269.8 | **+44.2** | Yes |
| 5 | **Google** | **Google AI Plus** | $4.99 | Gemini 4 Hydrogen (`xhigh`) | 1262 | 1229.3 | **+32.7** | Yes |
| 6 | **Google** | **Google AI Ultra (5x)** | $99.99 | Gemini 4 Neon (`xhigh`) | 1314 | 1316.7 | **-2.7** | |
| 7 | **Google** | **Google AI Ultra (20x)** | $199.99 | Gemini 4 Neon (`xhigh`) | 1314 | 1336.9 | **-22.9** | |
| 8 | **OpenAI** | **ChatGPT Plus** | $20.00 | GPT-6.1 Sol (`max`) | 1238 | 1269.8 | **-31.8** | |
| 9 | **OpenAI** | **ChatGPT Pro 100** | $100.00 | GPT-6 Astra (`max`) | 1282 | 1316.7 | **-34.7** | |
| 10 | **OpenAI** | **ChatGPT Pro 200** | $200.00 | GPT-6 Astra (`max`) | 1282 | 1336.9 | **-54.9** | |
| 11 | **OpenAI** | **ChatGPT Pro 500** | $500.00 | GPT-6 Astra (`max`) | 1282 | 1363.6 | **-81.6** | |
| 12 | **OpenAI** | **ChatGPT Go** | $8.00 | GPT-6 Luna (`max`) | 1100 | 1243.1 | **-143.1** | |

### Free Tiers (`$0/month`)

| Provider | Plan | Top Model (Effort) | Peak Arena Score | Context Window | Storage |
| --- | --- | --- | ---: | ---: | ---: |
| **Google** | Gemini Free | Gemini 4 Hydrogen (`high`) | **1244** | 32K | 15 GB |
| **Anthropic** | Claude Free | Claude Sonnet 5.5 (`high`) | **1190** | 200K | — |
| **OpenAI** | ChatGPT Free | GPT-6 Luna (`medium`) | **1061** | 32K | — |

---

## Capacity Scaling, Bundled Perks & API Break-Even

| Plan | Price/mo | Quota vs. `$20` Tier | Price per 1× Unit | Bundled API Credits | No 5-hr Lockout | Storage | API Break-Even (Peak Runs/mo) | API Break-Even (Workhorse Runs/mo) |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
| **Google AI Plus** | $4.99 | 0.5× | $9.98 | $0 | No | 0.4 TB | 3.3 | 5.5 |
| **ChatGPT Go** | $8.00 | 0.5× | $16.00 | $0 | No | — | 72.7 | 200.0 |
| **Google AI Pro** | $19.99 | 1× | $19.99 | $0 | No | 5 TB | 7.0 | 22.5 |
| **Claude Pro** | $20.00 | 1× | $20.00 | $0 | No | — | 2.3 | 9.0 |
| **ChatGPT Plus** | $20.00 | 1× | $20.00 | $0 | No | — | 13.8 | 40.0 |
| **Google AI Ultra (5x)** | $99.99 | 5× | $20.00 | $0 | No | 20 TB | 35.1 | 35.2 |
| **Claude Max** | $100.00 | 5× | $20.00 | **$100** | No | — | 5.6 | 35.6 |
| **ChatGPT Pro 100** | $100.00 | 5× | $20.00 | **$100** | Yes | — | 10.9 | 38.3 |
| **Google AI Ultra (20x)** | $199.99 | 20× | **$10.00** | $0 | No | 30 TB | 70.2 | 70.4 |
| **Claude Ultra** | $200.00 | 10× | $20.00 | **$200** | Yes | — | 11.2 | 71.2 |
| **ChatGPT Pro 200** | $200.00 | 10× | $20.00 | **$200** | Yes | — | 21.7 | 76.6 |
| **ChatGPT Pro 500** | $500.00 | 25× | $20.00 | **$500** | Yes | — | 54.3 | 191.6 |

---

## Methodology & Assumptions

- **Pricing & Plan Data ([`data/subscription_plans.csv`](data/subscription_plans.csv)):** Public US individual consumer subscription pricing as of December 2026 across OpenAI (`chatgpt.com`), Anthropic (`claude.com`), and Google (`gemini.google`). Monthly list prices are used for cross-provider comparability (annual discounts exist for `Claude Pro` at `$16.67/mo` and `Google AI Pro` at `$16.66/mo`).
- **Peak Accessible Model Mapping:** Each plan is mapped to the highest-scoring natively included model/effort configuration available in [`outputs/arena_score_vs_cost_ranking.csv`](outputs/arena_score_vs_cost_ranking.csv). Notes:
  - `Claude Fable 5.2` is natively included on `Claude Max` and `Ultra` (up to 50% of weekly quota) and pay-as-you-go usage credits only on `Claude Pro`.
  - `Google AI Ultra` unlocks `Gemini 4 Carbon` (`high` `1305` Elo) alongside higher limits on `Gemini 4 Neon` (`xhigh` `1314` Elo); because `Neon (xhigh)` edges out `Carbon (high)` in our Arena dataset, `1314` is used as the peak score and `Carbon (high)` is tracked as the Ultra workhorse.
  - `ChatGPT Plus` includes `GPT-6.1 Sol` (`max` `1238`) and rolling Work/Codex access to `GPT-6.2 Astra` (`xhigh` `1236`), while `ChatGPT Pro` unlocks flagship `GPT-6 Astra` (`max` `1282`).
- **Break-Even Calculation:** Defined as $\text{Monthly Price} / \text{Arena Benchmark API Cost}$ for both each plan's peak model and its everyday workhorse model. This measures how many Arena-equivalent workloads per month make the flat subscription cheaper than pay-as-you-go API rates (before even counting bundled API credits or cloud storage).

## Reproducing the Analysis

```bash
python analyze.py                # Generates outputs/arena_score_vs_cost_ranking.csv
python analyze_subscriptions.py  # Generates outputs/subscription_value_ranking.csv & chart
```
