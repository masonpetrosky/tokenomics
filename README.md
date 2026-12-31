# Tokenomics · Model value per task

[Interactive explorer](https://masonpetrosky.github.io/tokenomics/) · [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) · [Subscription rankings](SUBSCRIPTIONS.md) · [Benchmark data](data/aa_tasks.csv)

<!-- generated:overview -->
**GPT-6.3 Astra Medium** leads the December 29, 2026 API ranking with **168.37 quality** at **`$1.1023` per task**. Its value of 165.46 is 2.41 points ahead of Muse Ember 1.1 xHigh. GPT-6.3 Astra Max has the highest quality at 204.78 for `$7.6152`.

The [explorer](https://masonpetrosky.github.io/tokenomics/#ranking) covers 91 settings from 36 releases. All have results on 9 [Artificial Analysis benchmarks](https://artificialanalysis.ai/evaluations). Each setting combines a model release with a reasoning effort. Unspecified effort indicates that the profile supplies no effort label.
<!-- end:overview -->

## Explorer score options

The explorer defaults to the weighted Artificial Analysis score used in the reports. [Switch to Arena.ai](https://masonpetrosky.github.io/tokenomics/?score=arena) for Agent Arena points at the same AA prices. Each option fits its own API cost penalty and budget shares. The selector also applies to subscription tiers.

The [Arena snapshot](data/agent_arena.csv) supplies exact model and effort matches. For other efforts of a measured model, we interpolate between observations in weighted AA score space. Beyond the measured range we apply a pooled slope to the AA score difference from the nearest observation. We fit that slope by least squares after centering each score within its model. The explorer reports how many releases contribute to that slope. For each extrapolation, the slope check leaves out one contributing release at a time while retaining all measured anchors. The resulting score range describes sensitivity to calibration. Only directly measured scores display Arena’s reported confidence intervals. Models without a match are omitted.

[Measured Arena only](https://masonpetrosky.github.io/tokenomics/?score=measured) refits the task and hourly frontiers using direct observations, including those marked preliminary. The hourly view uses matched coding runs. Switching from task to hourly prices can change both the workload and the set of settings ranked.

Use **Rank by** to switch between cost per task and cost per hour. Open **Customize** to choose the quality score and providers. Subscription views name the plan to buy, compare the plans in each tier and estimate the work each covers in a month. The budget panel under the chart answers for one task or a whole month. Use **Share scenario** there to copy a link with the selected market, providers, pricing overrides, workload and table filters, including search text. Local file links work on the same machine. Shared links use the snapshot available when opened. The budget entry accepts dollar amounts outside the fit range without changing the fitted penalty.

For hourly API rankings, open **Compare coding attempts and hourly spend** under **How reliable is this ranking?** Both columns use the same timed settings. Cost per attempt is a different workload from the nine-test task average. The Arena transfer panel checks one endpoint difference per paired release against the slope from the other releases. Each trial applies one common slope to all extrapolations, keeps observations and interpolations fixed and refits the full market. The nearest-anchor trial sets that slope to zero. A single contributing release cannot support a held-out check.

The **single-input stress tests** in the same section change one measured Arena score to a reported interval endpoint or one agent’s hourly rate by ±5%, ±10% or ±20%. Each trial recalculates the full API penalty, then applies the selected providers, tier and multipliers. A change outside your selection can still move the fitted penalty. These trials illustrate possible reversals without assigning probabilities.

Displayed prices are rounded. Hover over a price, or expand a setting on a phone, for the exact price. Plan prices rest on estimated allowances, so they show three digits. A budget that matches the displayed price includes that setting. The slider moves evenly in log cost. Scores show one decimal and the gap to first place. The ranking table starts with seven columns. **Columns** adds points above or below the value line, budget hours, monthly use and other details. In subscription views, a token limit applies on top of the plan’s allowance. Separately billed settings never count as covered by a plan.

## Methodology

### Quality and task cost

<!-- generated:window -->
We use non-deprecated settings released after September 29, 2026 and through December 29, 2026. Each needs complete results and a positive cost per task on every benchmark. The 3-month window moves with each new snapshot. Score and price come directly from the same effort’s benchmark data.
<!-- end:window -->

1. Divide each result except AA-Briefcase by its cohort mean and multiply by 100. For Briefcase use `100 + 100 × (Elo − mean Elo) / 1500`. The fixed 1,500-point scale keeps the influence of a rating difference close to the original December cohort while making the score independent of the rating origin. Each setting counts once, including those off the frontier.
2. Weight each test by its mean dollar cost per task divided by the sum of the nine mean costs. A longer test gains no weight from having more questions. The weighted mean gives the setting’s quality. The cohort averages 100.
3. Average the nine task prices with equal weight for the API price. This is the cost of one task drawn uniformly from the tests. Caching is already reflected in the inputs.

<!-- generated:weights -->
| Benchmark | Mean result | Mean $/task | Weight |
| --- | ---: | ---: | ---: |
| Terminal-Bench-Science | 38.01 | $7.3748 | 29.15% |
| FrontierPhysics | 10.89 | $6.0215 | 23.80% |
| AA-Briefcase | 1,508.28 | $4.1865 | 16.55% |
| Terminal-Bench 4.1 | 44.78 | $3.4843 | 13.77% |
| FrontierCode-AA | 31.55 | $3.0237 | 11.95% |
| AutomationBench-AA | 66.03 | $0.6097 | 2.41% |
| GDP.pdf | 38.58 | $0.3282 | 1.30% |
| HLE-Diamond | 42.30 | $0.2388 | 0.94% |
| AA-Omniscience | 26.90 | $0.0293 | 0.12% |
<!-- end:weights -->

Scores use percentage points except for AA-Briefcase (overall Elo) and AA-Omniscience (native points). The importer removes AA’s v5.1.1 index weights from the individual weighted costs once and checks their sum against the profile total. The [input file](data/aa_tasks.csv) contains unweighted task costs and the AA ID and profile link for each setting. On refresh, both the means and weights change with the cohort. Compare quality within a snapshot.

### Fitting the price tradeoff

<!-- generated:budget -->
At every budget between **`$0.10` and `$10` per task**, find the highest affordable quality. Fit a line to that staircase using log₂ of the budget. Each doubling gets the same weight. The limits are a modeling choice and are independent of the most expensive efficient model. Unserved budgets below the cheapest setting are skipped. We rank every setting, including 5 below the floor and 3 above the ceiling.
<!-- end:budget -->

The [fit](tokenomics/frontier.py) integrates squared errors over each constant interval exactly. It uses the variance of the full continuous log-budget interval. Identical best choices split their shared interval. The **budget share** column gives the proportion of log budgets where a setting is best. Its influence on the slope also depends on where the interval falls.

<!-- generated:example -->
GPT-6.3 Astra xHigh has the largest budget share at 20.16%. Across the market, 2 efficient settings receive zero share because their intervals fall outside the fitting range.
<!-- end:example -->

### How stable is the API ranking?

<!-- generated:stability -->
**GPT-6.3 Astra Medium** ranks first in **11 of 16** alternative scenarios and in the top five in 14. Across all fitted scenarios, its rank ranges from 1 to 10.
<!-- end:stability -->

The [API workbook](outputs/aa_score_vs_cost_ranking.xlsx) lists winners and fitted penalties in **Scenarios** and every setting’s rank in **Rank Stability**. The explorer shows the same scenarios under the AA task controls. All use the full eligible cohort. We refit the frontier after each change.

- Compare the previous ratio to mean Elo with the fixed scale. Also test a 400-point scale, which gives the same Elo differences 3.75 times the influence.
- Give each release or each provider one vote when estimating the reference means and mean costs. Keep every setting in the ranking. The workbook lists the top five and largest rank movement for each scenario.
- Give all nine benchmarks equal quality weights while keeping the published task prices.
- Omit one benchmark at a time from both quality and cost. Renormalize the remaining weights.
- Change only the fit range to `$0.01–$1` or `$1–$100` per task.

Tied leaders each count as a win. Scenarios without an affordable interval are excluded from the counts. These are sensitivity checks. They cannot estimate the probability of winning or account for benchmark measurement error. The legacy ratio is only available with a positive mean Elo. In the hourly API view, compare fitted penalties and winners at $1–100, $1–30 and $0.25–25 per hour. Each range uses the same matched agents. A longer run lowers dollars per hour at a fixed task price, so check coding tasks per budget as well.

### Reading the results

<!-- generated:interpretation -->
- **Value** = quality − 20.65553 × log₂(price in dollars). Doubling the price costs 20.66 points. At `$1` the value equals the quality.
- **Vs. fit** = value − 145.60783 in the API view. This is the quality margin over the line at the setting’s price. Both columns give the same ordering within a view.
- **★ Pareto efficient** means no cheaper option scores as high and no option at the same price scores higher. Changing providers updates visible ranks and efficiency while preserving the full API fit. Search and Pareto-only filtering preserve those ranks.
- **Sensitivity** depends on the penalty per doubling. GPT-6.3 Astra Medium leads for penalties between 13.39 and 21.26. Lowering the ceiling to `$5` gives 22.91 points per doubling and puts Muse Ember 1.1 xHigh first. The workbook includes the switching points.
<!-- end:interpretation -->

## API ranking

<!-- generated:api-ranking -->
| Rank | Setting | API $/task | Quality | Value | Vs. fit | Budget share |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1 ★ | GPT-6.3 Astra Medium | $1.1023 | 168.37 | 165.46 | +19.86 | 12.67% |
| 2 ★ | Muse Ember 1.1 xHigh | $0.0706 | 84.05 | 163.05 | +17.45 | 0.00% |
| 3 ★ | GPT-6.2 Sol High | $0.5748 | 146.41 | 162.92 | +17.31 | 11.92% |
| 4 ★ | Muse Ember 1.1 Max | $0.0821 | 87.13 | 161.61 | +16.01 | 16.00% |
| 5 ★ | Muse Ember 1.1 High | $0.0583 | 76.51 | 161.18 | +15.58 | 0.00% |
| 6 ★ | GPT-6.2 Sol Medium | $0.4288 | 133.74 | 158.97 | +13.36 | 6.36% |
| 7 ★ | GPT-6.3 Astra High | $2.1494 | 181.27 | 158.46 | +12.86 | 7.31% |
| 8 ★ | GPT-6.2 Sol Max | $0.9952 | 158.13 | 158.27 | +12.66 | 2.22% |
| 9 | Claude Opus 5.6 Low | $1.3190 | 165.72 | 157.46 | +11.86 | 0.00% |
| 10 | GPT-6.2 Sol xHigh | $0.6505 | 143.57 | 156.38 | +10.77 | 0.00% |
<!-- end:api-ranking -->

[All settings and effort comparisons](https://masonpetrosky.github.io/tokenomics/#ranking) · [Download the full ranking and benchmark inputs](outputs/aa_score_vs_cost_ranking.xlsx)

![Quality versus mean cost and points above the fitted line](outputs/aa_score_vs_cost_ranking.png)

## Reproduce

Use Python 3.12 from the repository root. [requirements.txt](requirements.txt) pins the tested Python environment, including SciPy for the historical tests. Node.js 24 runs the explorer parity test. Without Node, the build still works and that test is skipped.

On macOS or Linux, create and activate a virtual environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

On Windows, use PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install the dependencies and check the committed results before rebuilding.

```bash
python -m pip install -r requirements.txt
python -m unittest
python run_all.py
```

The test suite rebuilds in a temporary directory. The final command replaces two Excel workbooks, three charts, both Markdown reports and the [Pages dashboard](docs/index.html) only after generation succeeds. The build is offline. The browser loads Plotly from a CDN. Rankings and controls work without it.

For a preview, call `build(output_root=existing_directory)` from `run_all` with a `Path`. This changes the destination only. Inputs, dashboard assets and Markdown templates come from the current checkout.

If publication fails, the build attempts to restore each previous file independently. An incomplete rollback leaves a `.build-*` directory in the destination. Close any locked reports, follow the error message to restore the listed backups or remove newly created files, then verify the reports before deleting the recovery directory.

## Where to make changes

| Component | Responsibility |
| --- | --- |
| [Data guide](data/README.md) | Input fields, units, identifiers and validation |
| [Snapshot](tokenomics/snapshot.py) | Import, eligibility, reference means and benchmark weights |
| [Frontier](tokenomics/frontier.py) and [ranking](tokenomics/ranking.py) | Budget fit, Pareto membership, rank and sensitivity |
| [Scenarios](tokenomics/sensitivity.py) | Paired benchmark omissions, Elo scaling and budget alternatives |
| [Subscriptions](tokenomics/subscriptions.py) and [configuration](tokenomics/config.py) | Eligibility, multipliers, tier labels and provider colors |
| [Reports](tokenomics/reports.py), [charts](tokenomics/charts.py) and [workbooks](tokenomics/workbooks.py) | Published Excel and PNG files |
| [Dashboard source](dashboard/) and [builder](tokenomics/dashboard.py) | HTML, CSS, interactive calculations and data embedding |
| [Summaries](tokenomics/summaries.py) and [tables](tokenomics/tables.py) | Generated report sections and rankings |
| [Tests](tests/) | Numerical checks, browser calculation parity, artifact checks and rollback |
| [Research](research/README.md) | Historical Arena analysis and curve comparisons |

The production modules live in `tokenomics/` so the command line works directly from a checkout. Edit the files in `dashboard/` to change the explorer. The build embeds them in one HTML file. Historical [inputs](data/historical/), [outputs](outputs/historical/) and [tests](tests/historical/) are separate from the live rankings.

## Refresh a snapshot

1. Run `python aa.py /path/to/aa_profiles.jsonl.gz --as-of YYYY-MM-DD` with the external AA model profiles for that day. If the export lacks version and weight metadata, first verify the nine weights against the source, then append `--assume-aa-version 5.1.1`. Explicit mismatches always stop the import. Review the exclusion counts.
2. Check the independent Arena and coding agent snapshots using the [data guide](data/README.md). Review the [plan list](data/plan_settings.csv) against the new snapshot. Reconcile expired IDs and verify the [subsidy rules](data/subscription_subsidies.xlsx).
3. Run `python run_all.py`. It stages all eight reports together, including the rankings and the Markdown regions between matching `generated` and `end` comments. Keep these markers intact. Review the handwritten pricing assumptions and tier notes whenever plans change.
4. Review **Source matches** in the API workbook. [Refresh or freeze the research inputs](research/README.md) and regenerate both audit CSVs before running `python -m unittest` with Node installed. Review ranking changes and chart labels before publishing. Use Git history to retrieve a previous snapshot with its matching code and assumptions.

## Development checks

[CI](.github/workflows/ci.yml) runs on Linux and Windows. To reproduce its checks from the repository root, activate the environment above and install the development tools.

```bash
python -m pip install -r requirements.txt ".[dev]"
python -m playwright install chromium
python -m pip check
ruff check .
ruff format --check .
```

Enable the browser tests with `export TOKENOMICS_BROWSER=chromium` in Bash or `$env:TOKENOMICS_BROWSER='chromium'` in PowerShell. Use `msedge` to test with an existing Edge installation. Without this variable the browser tests are skipped. The browser tests run offline. They load Plotly.js 2.35.2 from the pinned development package, verify marks and axes after a viewport change, check fallback without Plotly and record chart inputs after a delayed script load.

```bash
coverage run -m unittest -v
coverage report
```

Coverage includes branches in the production Python package and build script. For a focused numerical check, run `python -m unittest tests.test_budget tests.test_validation tests.test_refresh`.

The installable library contains the production Python modules. The data, dashboard assets, research code and report destinations live in the checkout. Run data-dependent commands from the repository root. For dashboard changes, edit `ranking.js` for calculations, `chart.js` for Plotly, `table.js` for sorting and rows, `controls.js` for events and `app.js` for shared state and rendering.
