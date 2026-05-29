"""
pages/prediction_page.py — AI meal demand prediction and waste risk alerts.
"""

from datetime import date, timedelta

import streamlit as st

import database
import prediction
from utils import MEAL_TYPES, SPECIAL_EVENTS, get_day_of_week


def render() -> None:
    """Show AI prediction form and results."""
    st.title("🤖 AI Meal Demand Prediction")
    st.markdown(
        "Predict **tomorrow's prepared quantity** using historical data and "
        "scikit-learn **Random Forest** regression."
    )

    record_count = database.get_dashboard_summary()["record_count"]
    if record_count < 5:
        st.warning(
            f"You have {record_count} record(s). Add at least 5 records for better predictions. "
            "Sample data is loaded automatically on first run."
        )

    tomorrow = date.today() + timedelta(days=1)
    tomorrow_weekday = get_day_of_week(tomorrow)

    st.subheader("Prediction Inputs (Tomorrow)")
    col1, col2 = st.columns(2)

    with col1:
        meal_type = st.selectbox("Meal Type", MEAL_TYPES, key="pred_meal")
        student_attendance = st.number_input(
            "Expected Student Attendance",
            min_value=0,
            value=450,
            step=10,
            key="pred_attendance",
        )

    with col2:
        day_of_week = st.selectbox(
            "Day of Week",
            [
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
                "Saturday",
                "Sunday",
            ],
            index=[
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
                "Saturday",
                "Sunday",
            ].index(tomorrow_weekday),
            key="pred_day",
        )
        special_event = st.selectbox(
            "Special Event", SPECIAL_EVENTS, key="pred_event"
        )

    if st.button("🔮 Predict Tomorrow's Demand", type="primary"):
        with st.spinner("Training model and generating prediction..."):
            result = prediction.predict_prepared_quantity(
                meal_type=meal_type,
                student_attendance=int(student_attendance),
                day_of_week=day_of_week,
                special_event=special_event,
            )

        if not result["success"]:
            st.error(result["message"])
            return

        st.markdown("---")
        st.subheader("📈 Prediction Results")

        m1, m2, m3 = st.columns(3)
        m1.metric("Prepared (Predicted)", result["predicted_prepared"])
        m2.metric("Est. Sold", result["predicted_sold"])
        m3.metric("Est. Waste", result["predicted_waste"])

        if result["waste_risk"] == "high":
            st.error(f"⚠️ **{result['message']}** — Consider reducing preparation.")
        else:
            st.success(f"✅ **{result['message']}**")

        st.info(f"💡 **Recommendation:** {result['recommendation']}")
        st.caption(f"📌 {result['confidence_note']}")

        # Example-style tips for presentation
        st.markdown("### 🍽️ Staff Action Summary")
        st.markdown(
            f"""
            - Prepare approximately **{result['predicted_prepared']}** {meal_type} meals tomorrow
            - Monitor attendance ({student_attendance} students expected)
            - Waste risk level: **{result['waste_risk'].upper()}**
            """
        )

    st.markdown("---")
    st.subheader("ℹ️ How the model works")
    st.markdown(
        """
        1. Reads all records from `cafeteria.db`
        2. Uses **meal type**, **attendance**, **day of week**, and **special event** as inputs
        3. Trains a **Random Forest** model to predict `prepared_quantity`
        4. Estimates waste using your historical waste rate
        5. Flags **high waste risk** if estimated waste ≥ 12 meals
        """
    )
