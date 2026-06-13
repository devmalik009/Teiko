# Loblaw Bio Immune Cell Analysis

This project loads immune cell count data from `Data/cell-count.csv` into SQLite, generates the required analysis outputs for Parts 1-4, and provides a small interactive dashboard to explore the results.

## Repository Structure

- `load_data.py`: Creates the SQLite database and loads the CSV.
- `part2_summary.py`: Builds the per-sample relative frequency summary table.
- `part3_analysis.py`: Runs the responder vs non-responder comparison and saves statistics plus a boxplot.
- `part4_subset_analysis.py`: Produces the baseline melanoma PBMC subset outputs.
- `dashboard_app.py`: Streamlit dashboard for viewing the generated results.
- `outputs/`: Generated tables and plots.
- `Data/cell-count.csv`: Input dataset.

## How to Run

These commands are the intended flow in GitHub Codespaces:

```bash
make setup
make pipeline
make dashboard
```

What each target does:

- `make setup`: installs Python dependencies from `requirements.txt`
- `make pipeline`: runs the full data pipeline from Part 1 through Part 4
- `make dashboard`: starts the local Streamlit dashboard server

You can also run the scripts individually:

```bash
python load_data.py
python part2_summary.py
python part3_analysis.py
python part4_subset_analysis.py
```

## Database Schema

The database uses two tables:

### `subjects`

One row per subject. This table stores metadata that stays constant across that subject's samples:

- `subject_id` primary key
- `project`
- `indication`
- `age`
- `gender`
- `treatment`
- `response`

### `samples`

One row per biological sample. This table stores measurements and sample-level metadata:

- `sample_id` primary key
- `subject_id` foreign key to `subjects.subject_id`
- `sample_type`
- `time_from_treatment_start`
- `b_cell`
- `cd8_t_cell`
- `cd4_t_cell`
- `nk_cell`
- `monocyte`

## Schema Rationale

The CSV repeats subject metadata across multiple sample rows, so the schema separates subject-level data from sample-level data. This keeps the database cleaner, reduces duplication, and makes joins for analysis straightforward.

This design works well for the current assignment because:

- subject filters such as indication, treatment, response, and gender live in one place
- sample filters such as sample type and treatment timepoint live in one place
- the five fixed immune cell populations can be analyzed directly from the `samples` table without extra joins

## How This Would Scale

If this expanded to hundreds of projects, thousands of samples, and broader analytics, this design would still scale reasonably well because the normalized split between subjects and samples avoids repeated metadata and supports indexed filtering.

Natural next steps for scaling would be:

- add indexes on frequently queried columns such as `indication`, `treatment`, `response`, `sample_type`, and `time_from_treatment_start`
- add a `projects` table if project-level metadata becomes important
- move immune cell counts into a long-format table like `cell_measurements(sample_id, population, count)` if the number of cell populations grows beyond a small fixed set

For this assignment, keeping the five populations as columns is a deliberate choice because it makes the code simpler and the outputs easier to inspect.

## Code Design Overview

The code is split by assignment part so each step is easy to understand and rerun:

- `load_data.py` handles only database creation and loading
- `part2_summary.py` creates the reusable relative-frequency summary table
- `part3_analysis.py` consumes the Part 2 output and produces statistical results plus a plot
- `part4_subset_analysis.py` runs the requested database subset queries and writes the answers to CSV files
- `dashboard_app.py` reads the generated files and displays them without recomputing the pipeline

This structure keeps each script focused on one job, makes debugging easier, and fits well with a `make pipeline` workflow.

## Output Files

After running `make pipeline`, the main generated outputs are:

- `cell_count.db`
- `outputs/tables/part2_cell_frequency_summary.csv`
- `outputs/tables/part3_population_statistics.csv`
- `outputs/plots/part3_responder_vs_non_responder_boxplot.png`
- `outputs/tables/part4_baseline_melanoma_pbmc_miraclib_samples.csv`
- `outputs/tables/part4_baseline_melanoma_pbmc_miraclib_summary.csv`

## Dashboard Link

After running `make dashboard`, open the local URL shown by Streamlit in Codespaces. In a standard local setup this is typically:

`http://localhost:8501`
