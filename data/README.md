# Ranking inputs

The current build reads five files. The [historical directory](historical/) contains the earlier Arena research inputs.

## AA snapshot

Each row of [aa_tasks.csv](aa_tasks.csv) represents one setting. The importer in [snapshot.py](../tokenomics/snapshot.py) accepts a plain or gzipped JSON Lines profile export. The external feed is required only to refresh the CSV. The importer checks the metadata and numerical fields, writes a temporary CSV and reloads it before replacing the current file. If validation or replacement fails, the previous file stays in place. The separate report build checks the new snapshot against plan eligibility.

| Fields | Meaning |
| --- | --- |
| Snapshot, Released | ISO dates. The release must be after the date three calendar months before the snapshot and on or before the snapshot. |
| AA ID | Unique setting identifier shared with the plan list. |
| Model, Effort | Unique display pair. Unspecified effort is a distinct label. |
| Provider, Profile | Provider name and public AA release URL. |
| Nine benchmark columns | The importer converts fractions from 0 through 1 to percentage points from 0 through 100. AA-Briefcase Elo and AA-Omniscience retain their native units. See the benchmark definitions in the importer. |
| Nine corresponding USD/task columns | Positive, finite, unweighted task prices. The importer removes the AA index weights once. Prompt caching is already reflected in these values. |

The importer recognizes `intelligenceIndexCostPerTask.version` (5.1.1 or v5.1.1) and fractional `evaluations[].weight` values. It checks all supplied metadata against [BENCHMARKS](../tokenomics/snapshot.py). When neither field is available, independently verify those fractions before passing `--assume-aa-version 5.1.1`. A matching total alone cannot detect redistribution among tests. Unknown, duplicated or renamed evaluation slugs require review. A missing breakdown is counted as incomplete.

The whole cohort determines the reference means and weights. Filtering the market must preserve those references.

## Import history and matching

New CLI imports save `data/imports/<snapshot SHA-256>/<event SHA-256>.json` with the collection date, index version, input-file digest, metadata checks, any explicit version assumption and inclusion or exclusion counts. The snapshot digest uses LF line endings, even on a CRLF checkout. The event digest identifies the full metadata, so different inputs or assumptions producing the same snapshot retain separate records. Repeated identical events reuse the verified record. An existing snapshot predating this feature has no reconstructed import history. Keep the matching records with each new snapshot. The hourly research comparison uses the original AA index weights, while the API ranking averages the nine unweighted task prices. Different dates are flagged for review when the relative cost difference exceeds 0.1%.

The API workbook’s **Source matches** sheet reconciles coding and Arena observations separately by exact model and effort. Check unused IDs for expired releases or renamed labels. An unmatched effort on a shared release is flagged for review even if it simply lacks observations. Missing matches and different collection dates are allowed.

## Subscription eligibility

[plan_settings.csv](plan_settings.csv) lists one row per approved AA ID. Model and Effort must match that ID in the snapshot. A duplicate, missing or mismatched entry stops the build. Review eligibility when a release leaves the rolling window. Additional model-level estimates are opt-in in the explorer.

## Subscription prices

The **Subsidy Multipliers** sheet of [subscription_subsidies.xlsx](subscription_subsidies.xlsx) supplies unique Model_Prefix values. The longest case-sensitive prefix wins and its provider must match the snapshot. API-only rules require a multiplier of one. Each Sub_Mult_20, Sub_Mult_100 and Sub_Mult_200 value divides the API cost to estimate effective dollars per task at full use. The dashboard groups settings by provider and identical multipliers across every tier. Its controls accept 1 through 80 in tenths. A matched rule outside that range or precision stops publication to avoid silently changing the displayed prices.

## Coding agent rates

[aa_coding_agents.csv](aa_coding_agents.csv) is an independent [AA Coding Agent Index](https://artificialanalysis.ai/agents/coding-agents) snapshot. Preserve the ISO collection date, unique Agent ID, Variant and exact Model and Effort labels on refresh. Each row supplies positive mean active seconds, USD and output tokens per task. Hourly rates divide each mean by mean active hours. Existing costs include caching. Input and cache counts are retained for reference.

Check unmatched labels after either snapshot changes. The explorer omits unmatched settings from hourly fits. When no matched rate is below $100/hour, task pricing stays available and the hourly selector is disabled. The collection date comes from the CSV. The independently collected Arena and AA snapshots can have different dates.

## Agent Arena

[agent_arena.csv](agent_arena.csv) starts from the December 28 Agent Arena snapshot. Refresh it independently using one snapshot date, unique Model and Effort pairs matching AA labels, numeric Score and boolean Preliminary. Costs are retained for reference. When provided, CI Low and CI High must be finite and bracket each measured score. The explorer displays these source intervals separately from the extrapolation sensitivity check. The explorer always prices tasks using AA. Without paired efforts to calibrate differences, only measured matches are shown.
