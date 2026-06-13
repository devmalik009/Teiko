from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "cell_count.db"
OUTPUT_DIR = ROOT / "outputs" / "tables"
OUTPUT_PATH = OUTPUT_DIR / "part2_cell_frequency_summary.csv"
POPULATIONS = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]


def fetch_samples(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    connection.row_factory = sqlite3.Row
    return connection.execute(
        """
        SELECT
            sample_id,
            b_cell,
            cd8_t_cell,
            cd4_t_cell,
            nk_cell,
            monocyte
        FROM samples
        ORDER BY sample_id
        """
    ).fetchall()


def build_summary_rows(samples: list[sqlite3.Row]) -> list[dict[str, object]]:
    summary_rows: list[dict[str, object]] = []

    for sample in samples:
        total_count = sum(int(sample[population]) for population in POPULATIONS)

        for population in POPULATIONS:
            count = int(sample[population])
            percentage = (count / total_count * 100) if total_count else 0.0
            summary_rows.append(
                {
                    "sample": sample["sample_id"],
                    "total_count": total_count,
                    "population": population,
                    "count": count,
                    "percentage": round(percentage, 4),
                }
            )

    return summary_rows


def write_summary(rows: list[dict[str, object]]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=["sample", "total_count", "population", "count", "percentage"],
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. Run python load_data.py first."
        )

    with sqlite3.connect(DB_PATH) as connection:
        samples = fetch_samples(connection)

    summary_rows = build_summary_rows(samples)
    write_summary(summary_rows)
    print(f"Wrote {len(summary_rows)} rows to {OUTPUT_PATH.relative_to(ROOT)}.")


if __name__ == "__main__":
    main()
