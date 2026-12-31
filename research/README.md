# Research and replication

## Hourly rate comparisons

From the checkout, run `python research/hourly_audit.py` to reconstruct weighted inference charges from `aa_tasks.csv`, `aa_timing.csv` and `aa_token_costs.csv`. The optional comparisons use `agent_arena.csv` and `arena_timing.csv`. Arena medians describe a different workload. Missing Arena matches leave blank comparisons in `outputs/hourly_audit.csv`.

Run `python research/coding_agent_rates.py` to reproduce `outputs/coding_agent_rates.csv` from the AA snapshot and timing data, `aa_coding_agents.csv`, `agent_arena.csv` and `vulcan_sol_runs.csv`. Vulcan applies only to matched Sol efforts. These scripts overwrite their own CSV outputs. The explorer uses the coding agent means directly.

The hourly audit compares the AA index-weighted cost reconstructed from the ranking date with the independent timing-date index cost. It flags absolute differences above 0.1% relative to the timing value. Review the dated inputs before attributing a difference to price changes. Neither column represents the uniform nine-test task price or a coding-agent workload.

### Refresh policy

The research scripts use the same AA IDs and Arena labels as the current build. Update `aa_timing.csv` and `aa_token_costs.csv` together for all eligible IDs, and `arena_timing.csv` for every Arena observation. Verify agent IDs against the coding snapshot. Keep the dated Vulcan run sample fixed unless a replacement with complete charges and durations is available. The output distinguishes a model match from an exact effort match and records the underlying run counts, dollars and seconds.

From the repository root, regenerate and check both CSVs with the pinned environment.

```bash
python research/hourly_audit.py
python research/coding_agent_rates.py
python -m unittest tests.test_audits
```

If input coverage cannot be refreshed, preserve the complete earlier checkout at its Git revision with its matching audit results. Do not combine its output with new identifiers. The production build runs independently of these research scripts.

## December 28 Arena analysis

This directory preserves the earlier Arena analysis. The public build uses the AA snapshot in [tokenomics](../tokenomics/) and never imports these modules.

Run the historical regression suite from the repository root with the pinned dependencies installed.

```bash
python -m unittest -v tests.historical.test_arena_quality
```

- [arena_snapshot.py](arena_snapshot.py) fixes the observation date, loads benchmark inputs and ranks the historical settings.
- [arena.py](arena.py) calibrates measurements and estimates results for other reasoning efforts.
- [curve_fits.py](curve_fits.py) compares frontier shapes. [quality.py](quality.py) models uncertainty in measured scores.
- [Historical data](../data/historical/) includes a frozen copy of the subsidy multipliers used by the regression suite. Changes to the live workbook should leave this fixture unchanged.

The suite recomputes the analysis and checks expected results. The [archived workbook and chart](../outputs/historical/) are preserved outputs. The production build leaves them untouched.
