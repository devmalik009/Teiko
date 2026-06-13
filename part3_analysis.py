from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".matplotlib"))

import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu


DB_PATH = ROOT / "cell_count.db"
SUMMARY_PATH = ROOT / "outputs" / "tables" / "part2_cell_frequency_summary.csv"
TABLE_OUTPUT_DIR = ROOT / "outputs" / "tables"
PLOT_OUTPUT_DIR = ROOT / "outputs" / "plots"
STATS_OUTPUT_PATH = TABLE_OUTPUT_DIR / "part3_population_statistics.csv"
PLOT_OUTPUT_PATH = PLOT_OUTPUT_DIR / "part3_responder_vs_non_responder_boxplot.png"
POPULATIONS = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]
RESPONSE_LABELS = {"yes": "Responder", "no": "Non-responder"}


def fetch_eligible_samples(connection: sqlite3.Connection) -> dict[str, str]:
    rows = connection.execute(
        """
        SELECT sa.sample_id, su.response
        FROM samples sa
        JOIN subjects su ON su.subject_id = sa.subject_id
        WHERE su.indication = 'melanoma'
          AND su.treatment = 'miraclib'
          AND sa.sample_type = 'PBMC'
          AND su.response IN ('yes', 'no')
        """
    ).fetchall()
    return {sample_id: response for sample_id, response in rows}


def read_filtered_summary(sample_responses: dict[str, str]) -> dict[str, dict[str, list[float]]]:
    grouped: dict[str, dict[str, list[float]]] = {
        population: {"yes": [], "no": []} for population in POPULATIONS
    }

    with SUMMARY_PATH.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            sample_id = row["sample"]
            response = sample_responses.get(sample_id)
            if response is None:
                continue

            population = row["population"]
            grouped[population][response].append(float(row["percentage"]))

    return grouped


def median(values: list[float]) -> float:
    ordered = sorted(values)
    size = len(ordered)
    midpoint = size // 2
    if size % 2 == 1:
        return ordered[midpoint]
    return (ordered[midpoint - 1] + ordered[midpoint]) / 2


def build_statistics_rows(grouped: dict[str, dict[str, list[float]]]) -> list[dict[str, object]]:
    statistics_rows: list[dict[str, object]] = []

    for population in POPULATIONS:
        responder_values = grouped[population]["yes"]
        non_responder_values = grouped[population]["no"]
        test_result = mannwhitneyu(
            responder_values,
            non_responder_values,
            alternative="two-sided",
        )

        statistics_rows.append(
            {
                "population": population,
                "responder_count": len(responder_values),
                "non_responder_count": len(non_responder_values),
                "responder_mean_percentage": round(
                    sum(responder_values) / len(responder_values), 4
                ),
                "non_responder_mean_percentage": round(
                    sum(non_responder_values) / len(non_responder_values), 4
                ),
                "responder_median_percentage": round(median(responder_values), 4),
                "non_responder_median_percentage": round(
                    median(non_responder_values), 4
                ),
                "p_value": round(test_result.pvalue, 6),
                "significant_at_0_05": "yes" if test_result.pvalue < 0.05 else "no",
            }
        )

    return statistics_rows


def write_statistics(rows: list[dict[str, object]]) -> None:
    TABLE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with STATS_OUTPUT_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "population",
                "responder_count",
                "non_responder_count",
                "responder_mean_percentage",
                "non_responder_mean_percentage",
                "responder_median_percentage",
                "non_responder_median_percentage",
                "p_value",
                "significant_at_0_05",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


def create_boxplot(grouped: dict[str, dict[str, list[float]]]) -> None:
    PLOT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, len(POPULATIONS), figsize=(20, 5), sharey=True)

    for axis, population in zip(axes, POPULATIONS):
        axis.boxplot(
            [grouped[population]["yes"], grouped[population]["no"]],
            labels=[RESPONSE_LABELS["yes"], RESPONSE_LABELS["no"]],
            patch_artist=True,
            boxprops={"facecolor": "#bdd7e7"},
            medianprops={"color": "#dd1c77", "linewidth": 2},
        )
        axis.set_title(population.replace("_", " ").title())
        axis.set_xlabel("Response")

    axes[0].set_ylabel("Relative frequency (%)")
    fig.suptitle("Melanoma PBMC Relative Frequencies: Miraclib Responders vs Non-responders")
    fig.tight_layout()
    fig.savefig(PLOT_OUTPUT_PATH, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. Run python load_data.py first."
        )
    if not SUMMARY_PATH.exists():
        raise FileNotFoundError(
            f"Summary table not found: {SUMMARY_PATH}. Run python part2_summary.py first."
        )

    with sqlite3.connect(DB_PATH) as connection:
        sample_responses = fetch_eligible_samples(connection)

    grouped = read_filtered_summary(sample_responses)
    statistics_rows = build_statistics_rows(grouped)
    write_statistics(statistics_rows)
    create_boxplot(grouped)

    significant = [
        row["population"]
        for row in statistics_rows
        if row["significant_at_0_05"] == "yes"
    ]
    print(f"Wrote statistics to {STATS_OUTPUT_PATH.relative_to(ROOT)}.")
    print(f"Wrote boxplot to {PLOT_OUTPUT_PATH.relative_to(ROOT)}.")
    print("Significant populations at p < 0.05:", ", ".join(significant) or "none")


if __name__ == "__main__":
    main()
