from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "Data" / "cell-count.csv"
DB_PATH = ROOT / "cell_count.db"


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        PRAGMA foreign_keys = ON;

        CREATE TABLE subjects (
            subject_id TEXT PRIMARY KEY,
            project TEXT NOT NULL,
            indication TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            treatment TEXT NOT NULL,
            response TEXT
        );

        CREATE TABLE samples (
            sample_id TEXT PRIMARY KEY,
            subject_id TEXT NOT NULL,
            sample_type TEXT NOT NULL,
            time_from_treatment_start INTEGER NOT NULL,
            b_cell INTEGER NOT NULL,
            cd8_t_cell INTEGER NOT NULL,
            cd4_t_cell INTEGER NOT NULL,
            nk_cell INTEGER NOT NULL,
            monocyte INTEGER NOT NULL,
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
        );
        """
    )


def load_rows(connection: sqlite3.Connection) -> int:
    subject_rows: dict[str, tuple[object, ...]] = {}
    sample_rows: list[tuple[object, ...]] = []

    with CSV_PATH.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)

        for row in reader:
            subject_id = row["subject"]
            subject_rows[subject_id] = (
                subject_id,
                row["project"],
                row["condition"],
                int(row["age"]),
                row["sex"],
                row["treatment"],
                row["response"] or None,
            )

            sample_rows.append(
                (
                    row["sample"],
                    subject_id,
                    row["sample_type"],
                    int(row["time_from_treatment_start"]),
                    int(row["b_cell"]),
                    int(row["cd8_t_cell"]),
                    int(row["cd4_t_cell"]),
                    int(row["nk_cell"]),
                    int(row["monocyte"]),
                )
            )

    connection.executemany(
        """
        INSERT INTO subjects (
            subject_id, project, indication, age, gender, treatment, response
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        subject_rows.values(),
    )

    connection.executemany(
        """
        INSERT INTO samples (
            sample_id,
            subject_id,
            sample_type,
            time_from_treatment_start,
            b_cell,
            cd8_t_cell,
            cd4_t_cell,
            nk_cell,
            monocyte
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        sample_rows,
    )

    return len(sample_rows)


def main() -> None:
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_PATH}")

    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as connection:
        create_schema(connection)
        sample_count = load_rows(connection)
        connection.commit()

    print(f"Created {DB_PATH.name} and loaded {sample_count} samples.")


if __name__ == "__main__":
    main()
