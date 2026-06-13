from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
SUMMARY_PATH = ROOT / "outputs" / "tables" / "part2_cell_frequency_summary.csv"
STATS_PATH = ROOT / "outputs" / "tables" / "part3_population_statistics.csv"
PART4_SAMPLES_PATH = ROOT / "outputs" / "tables" / "part4_baseline_melanoma_pbmc_miraclib_samples.csv"
PART4_SUMMARY_PATH = ROOT / "outputs" / "tables" / "part4_baseline_melanoma_pbmc_miraclib_summary.csv"
BOXPLOT_PATH = ROOT / "outputs" / "plots" / "part3_responder_vs_non_responder_boxplot.png"


def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        st.error(f"Missing file: {path.name}. Run `make pipeline` first.")
        st.stop()
    return pd.read_csv(path)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(245, 158, 11, 0.18), transparent 24%),
                radial-gradient(circle at top right, rgba(56, 189, 248, 0.12), transparent 26%),
                linear-gradient(180deg, #0f172a 0%, #111827 46%, #172033 100%);
            color: #e5e7eb;
        }
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 3rem;
            max-width: 1180px;
        }
        h1, h2, h3 {
            font-family: Georgia, "Palatino Linotype", serif;
            letter-spacing: -0.02em;
            color: #f8fafc;
        }
        p, li, div[data-testid="stMarkdownContainer"] {
            font-family: "Avenir Next", "Segoe UI", sans-serif;
        }
        div[data-testid="stMetric"] {
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.14);
            padding: 0.9rem 1rem;
            border-radius: 18px;
            box-shadow: 0 10px 24px rgba(2, 6, 23, 0.24);
        }
        div[data-testid="stMetric"] label {
            color: #94a3b8;
            font-weight: 700;
        }
        div[data-testid="stMetricValue"] {
            color: #f8fafc;
        }
        div[data-testid="stDataFrame"] {
            border-radius: 16px;
            overflow: hidden;
        }
        div[data-baseweb="select"] > div {
            background-color: rgba(15, 23, 42, 0.88);
            border-color: rgba(148, 163, 184, 0.18);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


st.set_page_config(page_title="Loblaw Bio Immune Cell Dashboard", layout="wide")
inject_styles()

st.title("Loblaw Bio Immune Cell Dashboard")
st.write(
    "This dashboard summarizes sample-level cell frequencies, responder analysis, "
    "and the baseline melanoma PBMC subset for miraclib-treated patients."
)

summary_df = load_csv(SUMMARY_PATH)
stats_df = load_csv(STATS_PATH)
part4_samples_df = load_csv(PART4_SAMPLES_PATH)
part4_summary_df = load_csv(PART4_SUMMARY_PATH)

sample_count = summary_df["sample"].nunique()
population_count = summary_df["population"].nunique()
significant_count = (stats_df["significant_at_0_05"] == "yes").sum()
baseline_count = len(part4_samples_df)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Samples in Part 2", sample_count)
col2.metric("Cell Populations", population_count)
col3.metric("Significant Populations", int(significant_count))
col4.metric("Baseline Part 4 Samples", baseline_count)

st.subheader("Part 2: Relative Frequency Summary")
selected_sample = st.selectbox(
    "Choose a sample to inspect",
    summary_df["sample"].drop_duplicates().sort_values().tolist(),
)
st.dataframe(
    summary_df.loc[summary_df["sample"] == selected_sample].reset_index(drop=True),
    use_container_width=True,
)

st.subheader("Part 3: Responders vs Non-responders")
st.dataframe(stats_df, use_container_width=True)
if BOXPLOT_PATH.exists():
    st.image(str(BOXPLOT_PATH), caption="Relative frequency boxplots by cell population")

st.subheader("Part 4: Baseline Melanoma PBMC Samples")
st.dataframe(part4_summary_df, use_container_width=True)

with st.expander("View baseline sample list"):
    st.dataframe(part4_samples_df, use_container_width=True)
