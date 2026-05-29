"""
pages/dashboard.py — Analytics dashboard with charts and metrics.
"""

import streamlit as st

import database
from utils import format_chart_title, records_to_dataframe, show_metric_row


def render() -> None:
    """Display cafeteria analytics dashboard."""
    st.title("📊 Cafeteria Analytics Dashboard")
    st.markdown("Visual overview of food preparation, sales, waste, and attendance.")

    records = database.get_all_records()
    if not records:
        st.warning("No data yet. Go to **Add Daily Data** to insert your first record.")
        return

    summary = database.get_dashboard_summary()
    df = records_to_dataframe(records)

    st.subheader("Key Metrics")
    show_metric_row(
        [
            ("🗑️ Total Waste", summary["total_waste"]),
            ("🍽️ Total Prepared", summary["total_prepared"]),
            ("✅ Total Sold", summary["total_sold"]),
            ("📉 Average Waste / Day", summary["avg_waste"]),
        ]
    )

    st.markdown("---")

    # --- Chart 1: Waste over time ---
    st.markdown(f"### {format_chart_title('Waste Over Time')}")
    waste_by_date = (
        df.groupby(df["date"].dt.date)["waste_quantity"]
        .sum()
        .reset_index()
        .rename(columns={"date": "Date", "waste_quantity": "Waste"})
    )
    waste_by_date.columns = ["Date", "Waste"]
    st.line_chart(waste_by_date.set_index("Date"))

    col_a, col_b = st.columns(2)

    with col_a:
        # --- Chart 2: Meal type comparison ---
        st.markdown(f"### {format_chart_title('Waste by Meal Type')}")
        meal_waste = (
            df.groupby("meal_type")["waste_quantity"]
            .sum()
            .reset_index()
            .rename(columns={"meal_type": "Meal", "waste_quantity": "Waste"})
        )
        st.bar_chart(meal_waste.set_index("Meal"))

    with col_b:
        # --- Chart 3: Attendance trend ---
        st.markdown(f"### {format_chart_title('Attendance Trend')}")
        attendance_trend = (
            df.groupby(df["date"].dt.date)["student_attendance"]
            .mean()
            .reset_index()
        )
        attendance_trend.columns = ["Date", "Attendance"]
        st.line_chart(attendance_trend.set_index("Date"))

    # --- Chart 4: Prepared vs Sold ---
    st.markdown(f"### {format_chart_title('Prepared vs Sold (Daily Totals)')}")
    daily_totals = df.groupby(df["date"].dt.date).agg(
        prepared=("prepared_quantity", "sum"),
        sold=("sold_quantity", "sum"),
    )
    st.bar_chart(daily_totals)

    st.markdown("---")
    st.subheader("📋 Recent Records")
    display_df = df.copy()
    display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
    st.dataframe(
        display_df[
            [
                "date",
                "meal_type",
                "prepared_quantity",
                "sold_quantity",
                "waste_quantity",
                "student_attendance",
                "special_event",
            ]
        ].tail(10),
        use_container_width=True,
        hide_index=True,
    )
