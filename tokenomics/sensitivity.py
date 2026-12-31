"""Refit the full AA task market under explicit alternatives to the published assumptions."""

from dataclasses import dataclass

import pandas as pd

from .frontier import BUDGET_HIGH, BUDGET_LOW
from .ranking import rank_settings
from .snapshot import ELO, ELO_SCALE, TESTS, relative_scores


@dataclass(frozen=True)
class Sensitivity:
    scenarios: pd.DataFrame
    ranks: pd.DataFrame


def balanced_scores(inputs, group):
    """Each group gets one vote for means and costs, then each setting is scored."""
    means = inputs.groupby(group)[TESTS].mean().mean()
    prices = inputs.groupby(group)[[f"{name} USD/task" for name in TESTS]].mean().mean().set_axis(TESTS)
    if (means.drop(ELO) <= 0).any():
        return None
    relative = inputs[TESTS].div(means.mask(means.index == ELO, 1))
    relative[ELO] = 1 + (inputs[ELO] - means[ELO]) / ELO_SCALE
    return 100 * (relative @ (prices / prices.sum()))


def sensitivity(snapshot: pd.DataFrame, ranked: pd.DataFrame) -> Sensitivity:
    # Keep the same settings in every scenario. Align by ID, never by published rank.
    inputs = snapshot.set_index("AA ID").loc[ranked["AA ID"]]
    relative = relative_scores(inputs)
    prices = inputs[[f"{name} USD/task" for name in TESTS]].set_axis(TESTS, axis=1)
    baseline = ranked.set_index("AA ID")
    leader = baseline.index[0]
    scenarios, ranks = [], {}

    def record(name, result):
        positions = result.set_index("AA ID").Rank
        ranks[name] = positions.reindex(baseline.index)
        winners = result.loc[result.Rank == 1]
        scenarios.append(
            {
                "Scenario": name,
                "Winner": " / ".join(f"{r.Model} {r.Effort}" for r in winners.itertuples()),
                "Score per Doubling": result["Score per Doubling"].iloc[0],
                "Original leader rank": positions.at[leader],
                "Top five": " / ".join(
                    f"{r.Model} {r.Effort}" for r in result[result.Rank <= 5].itertuples()
                ),
                "Max rank movement": (positions - baseline.Rank).abs().max(),
            }
        )

    record("Published", ranked)

    def refit(label, market, low=BUDGET_LOW, high=BUDGET_HIGH):
        if market.Cost.min() >= high:
            scenarios.append({"Scenario": label, "Winner": "No affordable interval"})
            return
        result, _ = rank_settings(market, budget=(low, high))
        record(label, result)

    weights = prices.mean() / prices.mean().sum()
    if inputs[ELO].mean() > 0:
        legacy = inputs[TESTS] / inputs[TESTS].mean()
        refit("Legacy Elo ratio", ranked.assign(Score=100 * (legacy @ weights).to_numpy()))
    refit(
        "400-point Elo scale", ranked.assign(Score=100 * (relative_scores(inputs, 400) @ weights).to_numpy())
    )
    for key, label in [("Model", "release"), ("Provider", "provider")]:
        balanced = balanced_scores(inputs, key)
        if balanced is None:
            scenarios.append({"Scenario": "Equal vote per " + label, "Winner": "Nonpositive reference"})
            continue
        refit("Equal vote per " + label, ranked.assign(Score=balanced.to_numpy()))
    refit("Equal weights", ranked.assign(Score=100 * relative.mean(axis=1).to_numpy()))
    for name in TESTS:
        costs = prices.drop(columns=name)
        weights = costs.mean() / costs.mean().sum()
        scores = 100 * (relative[costs.columns] @ weights)
        refit(f"Without {name}", ranked.assign(Score=scores.to_numpy(), Cost=costs.mean(axis=1).to_numpy()))
    for low, high in [(0.01, 1), (1, 100)]:
        refit(f"Budget ${low:g} to ${high:g}", ranked, low, high)

    matrix = pd.DataFrame(ranks)
    alternatives = matrix.drop(columns="Published")
    summary = baseline[["Model", "Effort"]].assign(
        Best=matrix.min(axis=1),
        Worst=matrix.max(axis=1),
        **{
            "Alternative wins": alternatives.eq(1).sum(axis=1),
            "Alternative top 5": alternatives.le(5).sum(axis=1),
        },
    )
    return Sensitivity(pd.DataFrame(scenarios), summary.join(matrix).reset_index())
