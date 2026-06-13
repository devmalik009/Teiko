from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "cell_count.db"
OUTPUT_DIR = ROOT / "outputs" / "tables"
SAMPLES_OUTPUT_PATH = OUTPUT_DIR / "part4_baseline_melanoma_pbmc_miraclib_samples.csv"
SUMMARY_OUTPUT_PATH = OUTPUT_DIR / "part4_baseline_melanoma_pbmc_miraclib_summary.csv"


def fetch_baseline_samples(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    connection.row_factory = sqlite3.Row
    return connection.execute(
        """
        SELECT
            su.project,
            su.subject_id,
            su.response,
            su.gender,
            sa.sample_id,
            sa.sample_type,
            sa.time_from_treatment_start
        FROM samples sa
        JOIN subjects su ON su.subject_id = sa.subject_id
        WHERE su.indication = 'melanoma'
          AND su.treatment = 'miraclib'
          AND sa.sample_type = 'PBMC'
          AND sa.time_from_treatment_start = 0
        ORDER BY su.project, su.subject_id, sa.sample_id
        """
    ).fetchall()


def write_sample_table(rows: list[sqlite3.Row]) -> None:
    with SAMPLES_OUTPUT_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=[
                "project",
                "subject_id",
                "response",
                "gender",
                "sample_id",
                "sample_type",
                "time_from_treatment_start",
            ],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row))


def build_summary_rows(rows: list[sqlite3.Row]) -> list[dict[str, object]]:
    project_counts: dict[str, int] = {}
    response_counts: dict[str, int] = {}
    gender_counts: dict[str, int] = {}

    for row in rows:
        project_counts[row["project"]] = project_counts.get(row["project"], 0) + 1
        response_counts[row["response"]] = response_counts.get(row["response"], 0) + 1
        gender_counts[row["gender"]] = gender_counts.get(row["gender"], 0) + 1

    summary_rows: list[dict[str, object]] = []

    for project, count in sorted(project_counts.items()):
        summary_rows.append({"metric": "samples_per_project", "category": project, "count": count})

    for response, count in sorted(response_counts.items()):
        summary_rows.append(
            {"metric": "subjects_per_response", "category": response, "count": count}
        )

    for gender, count in sorted(gender_counts.items()):
        summary_rows.append({"metric": "subjects_per_gender", "category": gender, "count": count})

    return summary_rows


def write_summary_table(rows: list[dict[str, object]]) -> None:
    with SUMMARY_OUTPUT_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["metric", "category", "count"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. Run python load_data.py first."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as connection:
        baseline_rows = fetch_baseline_samples(connection)

    write_sample_table(baseline_rows)
    summary_rows = build_summary_rows(baseline_rows)
    write_summary_table(summary_rows)

    print(f"Wrote {len(baseline_rows)} baseline samples to {SAMPLES_OUTPUT_PATH.relative_to(ROOT)}.")
    print(f"Wrote summary counts to {SUMMARY_OUTPUT_PATH.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
