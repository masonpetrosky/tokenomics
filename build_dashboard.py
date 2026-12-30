"""Build the public explorer from the same AA snapshot and fit as the workbooks."""

import pandas as pd

from tokenomics.config import ROOT
from tokenomics.dashboard import write_dashboard
from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.subscriptions import SUBSIDY_PATH, analyze_plans


def main() -> None:
    data, refs = load_dataset()
    ranked, fit = rank_settings(data)
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    path = ROOT / "docs" / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    write_dashboard(path, ranked, fit, refs, analyze_plans(ranked, rules))


if __name__ == "__main__":
    main()
