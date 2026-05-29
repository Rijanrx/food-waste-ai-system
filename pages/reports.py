"""
pages/reports.py — Summary reports and downloadable data export.
"""

import streamlit as st

import database
from utils import plot_waste_by_meal_chart, records_to_dataframe


def render() -> None:
    """Show sustainability report and export table."""
    st.title("📋 Sustainability Report")
    st.markdown("Summary insights for presentations and cafeteria planning.")

    records = database.get_all_records()
    if not records:
        st.warning("No records available. Add data first to generate a report.")
        return

    summary = database.get_dashboard_summary()
    df = records_to_dataframe(records)

    st.subheader("📌 Overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Records", summary["record_count"])
    c2.metric("Total Waste (meals)", summary["total_waste"])
    c3.metric(
        "Overall Waste Rate",
        f"{(summary['total_waste'] / max(summary['total_prepared'], 1) * 100):.1f}%",
    )

    st.markdown("---")
    st.subheader("🏆 Highlights")

    # Highest waste day
    daily_waste = df.groupby(df["date"].dt.date)["waste_quantity"].sum()
    worst_day = daily_waste.idxmax()
    worst_waste = int(daily_waste.max())

    # Best performing meal (lowest average waste %)
    meal_stats = df.groupby("meal_type").agg(
        prepared=("prepared_quantity", "sum"),
        waste=("waste_quantity", "sum"),
    )
    meal_stats["waste_rate"] = (meal_stats["waste"] / meal_stats["prepared"].replace(0, 1)) * 100
    best_meal = meal_stats["waste_rate"].idxmin()
    best_rate = meal_stats.loc[best_meal, "waste_rate"]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**🔴 Highest waste day:** {worst_day} ({worst_waste} meals wasted)")
    with col2:
        st.markdown(
            f"**🟢 Best performing meal:** {best_meal.title()} "
            f"({best_rate:.1f}% average waste rate)"
        )

    st.markdown("---")
    st.subheader("🌍 Sustainability Insights")

    avg_waste_pct = (summary["total_waste"] / max(summary["total_prepared"], 1)) * 100
    insights = [
        f"Your cafeteria logged **{summary['record_count']}** daily meal entries.",
        f"Average waste per record is **{summary['avg_waste']}** meals.",
        f"Overall waste rate is **{avg_waste_pct:.1f}%** of prepared food.",
    ]

    if avg_waste_pct > 10:
        insights.append(
            "⚠️ Waste rate is above 10%. Use **AI Prediction** to adjust tomorrow's preparation."
        )
    else:
        insights.append(
            "✅ Waste rate is relatively controlled. Keep logging data to maintain trends."
        )

    if "Sports Day" in df["special_event"].values or "Cultural Event" in df["special_event"].values:
        insights.append(
            "📅 Special events increase attendance — plan extra preparation but monitor leftovers."
        )

    for line in insights:
        st.markdown(f"- {line}")

    st.markdown("---")
    st.subheader("📊 Waste Chart (Matplotlib)")
    st.pyplot(plot_waste_by_meal_chart(df), use_container_width=True)

    st.markdown("---")
    st.subheader("📥 Download Data")

    export_df = df.copy()
    export_df["date"] = export_df["date"].dt.strftime("%Y-%m-%d")

    st.dataframe(export_df, use_container_width=True, hide_index=True)

    csv_data = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download CSV Report",
        data=csv_data,
        file_name="cafeteria_food_waste_report.csv",
        mime="text/csv",
        type="primary",
    )

    st.caption("Use this CSV in Excel or your final-year project report appendix.")
