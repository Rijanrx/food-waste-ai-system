"""
utils.py — Helper functions for charts, dates, and waste calculations.
"""

from datetime import datetime

import pandas as pd
import streamlit as st

# Green sustainability theme (injected once from app.py)
GREEN_THEME_CSS = """
<style>
    .main-header {
        color: #1b5e20;
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #388e3c;
        font-size: 1.1rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        padding: 1.2rem;
        border-radius: 12px;
        border-left: 5px solid #2e7d32;
        margin-bottom: 0.5rem;
    }
    .sustainability-box {
        background-color: #f1f8e9;
        padding: 1rem 1.2rem;
        border-radius: 10px;
        border: 1px solid #aed581;
        margin: 1rem 0;
    }
    div[data-testid="stSidebar"] {
        background-color: #f1f8e9;
    }
    .stMetric label {
        color: #2e7d32 !important;
    }
</style>
"""


def apply_green_theme() -> None:
    """Apply custom CSS for a clean green UI."""
    st.markdown(GREEN_THEME_CSS, unsafe_allow_html=True)


def get_day_of_week(date_value) -> str:
    """Convert a date (datetime or string) to weekday name."""
    if isinstance(date_value, str):
        date_value = datetime.strptime(date_value, "%Y-%m-%d")
    return date_value.strftime("%A")


def calculate_waste_percent(prepared: int, waste: int) -> float:
    """Waste as percentage of prepared meals. Returns 0 if prepared is 0."""
    if prepared <= 0:
        return 0.0
    return round((waste / prepared) * 100, 2)


def records_to_dataframe(records: list[dict]) -> pd.DataFrame:
    """Convert database records to a pandas DataFrame."""
    if not records:
        return pd.DataFrame(
            columns=[
                "id",
                "date",
                "meal_type",
                "prepared_quantity",
                "sold_quantity",
                "waste_quantity",
                "student_attendance",
                "special_event",
                "day_of_week",
                "notes",
            ]
        )
    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"])
    df["waste_percent"] = df.apply(
        lambda r: calculate_waste_percent(
            int(r["prepared_quantity"]), int(r["waste_quantity"])
        ),
        axis=1,
    )
    return df


def format_chart_title(title: str) -> str:
    """Consistent chart section titles."""
    return f"📊 {title}"


def show_metric_row(labels_values: list[tuple[str, str | int | float]]) -> None:
    """Display a row of Streamlit metrics in columns."""
    cols = st.columns(len(labels_values))
    for col, (label, value) in zip(cols, labels_values):
        col.metric(label, value)


MEAL_TYPES = ["breakfast", "lunch", "dinner"]
SPECIAL_EVENTS = ["None", "Sports Day", "Cultural Event", "Guest Lecture", "Exam Week", "Holiday"]


def plot_waste_by_meal_chart(df: pd.DataFrame):
    """
    Create a simple matplotlib bar chart (used on Reports page).
    Returns a matplotlib figure object for st.pyplot().
    """
    import matplotlib.pyplot as plt

    meal_waste = df.groupby("meal_type")["waste_quantity"].sum()
    fig, ax = plt.subplots(figsize=(6, 3.5))
    colors = ["#66bb6a", "#43a047", "#2e7d32"]
    meal_waste.plot(kind="bar", ax=ax, color=colors[: len(meal_waste)], edgecolor="white")
    ax.set_title("Total Waste by Meal Type", fontsize=12, color="#1b5e20")
    ax.set_xlabel("Meal Type")
    ax.set_ylabel("Waste (meals)")
    ax.tick_params(axis="x", rotation=0)
    fig.patch.set_facecolor("#f9fff9")
    plt.tight_layout()
    return fig
