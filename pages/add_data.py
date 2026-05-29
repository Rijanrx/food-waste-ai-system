"""
pages/add_data.py — Form to add daily cafeteria food records.
"""

from datetime import date

import streamlit as st

import database
from utils import MEAL_TYPES, SPECIAL_EVENTS, calculate_waste_percent, get_day_of_week


def render() -> None:
    """Show the add daily data form."""
    st.title("➕ Add Daily Cafeteria Data")
    st.markdown("Enter today's (or any day's) meal information. Data is saved to **SQLite**.")

    with st.form("add_food_record_form", clear_on_submit=False):
        col1, col2 = st.columns(2)

        with col1:
            record_date = st.date_input("Date", value=date.today())
            meal_type = st.selectbox("Meal Type", MEAL_TYPES)
            prepared_quantity = st.number_input(
                "Prepared Quantity (meals)", min_value=0, value=100, step=1
            )
            sold_quantity = st.number_input(
                "Sold Quantity (meals)", min_value=0, value=90, step=1
            )

        with col2:
            waste_quantity = st.number_input(
                "Waste Quantity (meals)", min_value=0, value=10, step=1
            )
            student_attendance = st.number_input(
                "Student Attendance (count)", min_value=0, value=400, step=10
            )
            special_event = st.selectbox("Special Event", SPECIAL_EVENTS)
            notes = st.text_area("Notes (optional)", placeholder="e.g. Rainy day, low turnout")

        submitted = st.form_submit_button("💾 Save Record", type="primary")

    if submitted:
        date_str = record_date.strftime("%Y-%m-%d")
        day_name = get_day_of_week(record_date)

        if sold_quantity > prepared_quantity:
            st.error("Sold quantity cannot be greater than prepared quantity.")
            return

        if waste_quantity + sold_quantity > prepared_quantity:
            st.warning(
                "Waste + sold exceeds prepared. Saving anyway — please verify your numbers."
            )

        record_id = database.insert_record(
            date=date_str,
            meal_type=meal_type,
            prepared_quantity=int(prepared_quantity),
            sold_quantity=int(sold_quantity),
            waste_quantity=int(waste_quantity),
            student_attendance=int(student_attendance),
            special_event=special_event,
            day_of_week=day_name,
            notes=notes.strip(),
        )

        waste_pct = calculate_waste_percent(int(prepared_quantity), int(waste_quantity))
        st.success(f"✅ Record saved successfully! (ID: {record_id})")
        st.info(f"Waste rate for this entry: **{waste_pct}%** | Day: **{day_name}**")

        # Retrain model in background on next prediction use
        st.caption("The AI model will use this new record on the next prediction.")
