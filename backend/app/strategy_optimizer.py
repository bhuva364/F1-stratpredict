"""
F1 StratPredict strategy optimizer.

This module reproduces the strategy-search logic from Cell 249 of
F1_StratPredict_01_Data_Collection.ipynb.

Important:
- The optimizer uses empirical tyre-age curves, not HGB predictions.
- Fuel sensitivities and pit loss are assumptions from the notebook.
- Cost is an estimated strategy cost score, not total race time.
- Input tyre_age_curves.csv must contain:
  compound, tyre_age, no_correction, correction_0.03,
  correction_0.05, correction_0.07, observations
"""

from itertools import combinations, product
from math import isfinite
from typing import Any

import pandas as pd


__all__ = (
    "COMPOUNDS",
    "FUEL_SENSITIVITIES",
    "MIN_STINT_LENGTH",
    "PIT_LOSS",
    "RACE_LAPS",
    "get_best_strategy",
    "load_strategy_comparison",
    "optimize_strategies",
)


RACE_LAPS = 57
COMPOUNDS = ["SOFT", "MEDIUM", "HARD"]
FUEL_SENSITIVITIES = [0.00, 0.03, 0.05, 0.07]
PIT_LOSS = 23.115
MIN_STINT_LENGTH = 5


def _curve_column(sensitivity: float) -> str:
    """Return the matching column in tyre_age_curves.csv."""
    if sensitivity == 0:
        return "no_correction"
    return f"correction_{sensitivity:.2f}"


def _build_lookup(
    curve_df: pd.DataFrame, sensitivity: float
) -> dict[tuple[str, int], float]:
    """Build (compound, tyre_age) -> empirical mean lap-time change."""
    column = _curve_column(sensitivity)
    required = {"compound", "tyre_age", column}
    missing = required.difference(curve_df.columns)
    if missing:
        raise ValueError(
            f"tyre_age_curves.csv is missing required columns: {sorted(missing)}"
        )

    subset = curve_df[["compound", "tyre_age", column]].dropna()
    lookup = {}
    for row in subset.itertuples(index=False):
        lookup[(str(row[0]), int(row[1]))] = float(row[2])
    return lookup


def _generate_allocations(
    race_laps: int = RACE_LAPS,
) -> dict[int, list[tuple[int, ...]]]:
    """Generate exact stint-length allocations for 1, 2, and 3 stops."""
    allocations = {}

    for stops in [1, 2, 3]:
        valid_allocations = []

        for boundaries in combinations(
            range(MIN_STINT_LENGTH, race_laps - MIN_STINT_LENGTH + 1),
            stops,
        ):
            lengths = []
            previous = 0

            for boundary in boundaries:
                lengths.append(boundary - previous)
                previous = boundary

            lengths.append(race_laps - previous)

            if all(length >= MIN_STINT_LENGTH for length in lengths):
                valid_allocations.append(tuple(lengths))

        allocations[stops] = valid_allocations

    return allocations


def optimize_strategies(
    curve_df: pd.DataFrame,
    race_laps: int = RACE_LAPS,
    compounds: list[str] | None = None,
    fuel_sensitivities: list[float] | None = None,
    pit_loss: float = PIT_LOSS,
) -> dict[str, Any]:
    """
    Run the notebook's compound-compliant strategy search.

    Returns:
        {
            "audit": DataFrame,
            "strategies": DataFrame,
            "best_strategies": DataFrame,
            "best_per_scenario": DataFrame,
            "theoretical_candidates_per_scenario": int
        }
    """
    compounds = compounds or COMPOUNDS
    fuel_sensitivities = (
        fuel_sensitivities
        if fuel_sensitivities is not None
        else FUEL_SENSITIVITIES
    )

    allocations = _generate_allocations(race_laps)

    theoretical_count = sum(
        len(allocations[stops]) * len(compounds) ** (stops + 1)
        for stops in [1, 2, 3]
    )

    rebuilt_results = []
    scenario_counts = []

    for sensitivity in fuel_sensitivities:
        lookup = _build_lookup(curve_df, sensitivity)

        compound_compliant = 0
        coverage_valid = 0

        for stops in [1, 2, 3]:
            for plan in product(compounds, repeat=stops + 1):

                # Require at least two different dry compounds.
                if len(set(plan)) < 2:
                    continue

                for lengths in allocations[stops]:
                    compound_compliant += 1
                    tyre_cost = 0.0
                    valid = True

                    for compound, length in zip(plan, lengths):
                        for age in range(4, length + 1):
                            key = (compound, age)

                            if key not in lookup:
                                valid = False
                                break

                            tyre_cost += lookup[key]

                        if not valid:
                            break

                    if valid:
                        coverage_valid += 1
                        rebuilt_results.append(
                            {
                                "fuel_sensitivity": sensitivity,
                                "stops": stops,
                                "compound_plan": " → ".join(plan),
                                "stint_plan": " → ".join(map(str, lengths)),
                                "tyre_cost": tyre_cost,
                                "pit_loss": stops * pit_loss,
                                "estimated_cost": tyre_cost + stops * pit_loss,
                            }
                        )

        scenario_counts.append(
            {
                "fuel_sensitivity": sensitivity,
                "theoretical_candidates": theoretical_count,
                "compound_compliant_candidates": compound_compliant,
                "coverage_valid_strategies": coverage_valid,
                "excluded_by_coverage": compound_compliant - coverage_valid,
            }
        )

    strategy_columns = [
        "fuel_sensitivity",
        "stops",
        "compound_plan",
        "stint_plan",
        "tyre_cost",
        "pit_loss",
        "estimated_cost",
    ]
    strategies_df = pd.DataFrame(rebuilt_results, columns=strategy_columns)
    audit_df = pd.DataFrame(scenario_counts)

    if not strategies_df.empty:
        strategies_df["stint_lengths"] = strategies_df["stint_plan"].apply(
            lambda value: [int(part) for part in value.split(" → ")]
        )

        best_strategies = (
            strategies_df.sort_values(
                ["fuel_sensitivity", "estimated_cost"]
            )
            .groupby("fuel_sensitivity")
            .head(10)
            .reset_index(drop=True)
        )

        best_per_scenario = (
            best_strategies.groupby("fuel_sensitivity")
            .head(1)
            .reset_index(drop=True)
        )
    else:
        strategies_df["stint_lengths"] = pd.Series(dtype=object)
        best_strategies = strategies_df.copy()
        best_per_scenario = strategies_df.copy()

    return {
        "audit": audit_df,
        "strategies": strategies_df,
        "best_strategies": best_strategies,
        "best_per_scenario": best_per_scenario,
        "theoretical_candidates_per_scenario": theoretical_count,
    }


def load_strategy_comparison(csv_path: str) -> pd.DataFrame:
    """
    Load the already-calculated simulator-vs-actual comparison.

    The notebook calculates actual Verstappen strategy costs from a
    separate 15-observation curve threshold. That lower-threshold data
    is not contained in tyre_age_curves.csv (which uses 30 observations),
    so this function reads the separately exported comparison CSV rather
    than attempting to recalculate it from the 30-observation curves.
    """
    comparison = pd.read_csv(csv_path)
    required = {
        "fuel_sensitivity",
        "simulator_cost",
        "actual_cost",
        "difference",
    }
    missing = required.difference(comparison.columns)
    if missing:
        raise ValueError(
            f"strategy_comparison.csv is missing columns: {sorted(missing)}"
        )
    return comparison


def get_best_strategy(
    result: dict[str, Any], fuel_sensitivity: float
) -> dict[str, Any] | None:
    """Return the lowest estimated-cost strategy for one sensitivity."""
    best = result["best_per_scenario"]
    selected = best[best["fuel_sensitivity"] == fuel_sensitivity]

    if selected.empty:
        return None

    row = selected.iloc[0]
    return {
        "fuel_sensitivity": float(row["fuel_sensitivity"]),
        "stops": int(row["stops"]),
        "compound_plan": row["compound_plan"],
        "stint_plan": row["stint_plan"],
        "tyre_cost": float(row["tyre_cost"]),
        "pit_loss": float(row["pit_loss"]),
        "estimated_cost": float(row["estimated_cost"]),
    }
