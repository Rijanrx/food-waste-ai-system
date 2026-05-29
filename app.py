"""
app.py — Main entry point for the Food Waste AI System.

Run locally:
    streamlit run app.py

This file sets up the green theme, sidebar navigation, and home page.
"""

import streamlit as st

import database
import prediction
from utils import apply_green_theme, show_metric_row

# Page modules (each file ends with render() for st.navigation)
from pages import add_data, dashboard, prediction_page, reports

# ---------------------------------------------------------------------------
# Page configuration (must be first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Smart Food Waste Reduction",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_green_theme()


@st.cache_data(show_spinner=False)
def _get_cached_accuracy() -> float:
    """Cache model accuracy so the home page stays fast."""
    return prediction.get_model_accuracy()


# Ensure database exists and load sample data on first run
database.create_table()
if database.get_dashboard_summary()["record_count"] == 0:
    database.seed_sample_data()


def render_home() -> None:
    """Landing page with project overview and summary cards."""
    st.markdown(
        '<p class="main-header">AI-Based Smart Food Waste Reduction System</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="sub-header">Smart Prediction for Sustainable Dining</p>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        This web application helps **university cafeterias** reduce daily food waste
        by collecting meal data, analyzing trends, and using **machine learning**
        to predict how many meals to prepare tomorrow.
        """
    )

    st.markdown(
        """
        <div class="sustainability-box">
        🌍 <strong>Sustainability Message:</strong> Every meal saved from the bin
        reduces carbon footprint and supports campus zero-waste goals.
        Small changes in preparation planning can make a big environmental impact.
        </div>
        """,
        unsafe_allow_html=True,
    )

    summary = database.get_dashboard_summary()
    accuracy = _get_cached_accuracy()

    st.subheader("📌 Quick Overview")
    show_metric_row(
        [
            ("📝 Total Food Records", summary["record_count"]),
            ("🗑️ Total Waste (meals)", summary["total_waste"]),
            ("🎯 Prediction Accuracy", f"{accuracy}%"),
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### ✅ What this system does")
        st.markdown(
            """
            - Records daily meal preparation and sales
            - Tracks student attendance and special events
            - Visualizes waste patterns on dashboards
            - Predicts tomorrow's meal demand with AI
            - Generates sustainability reports
            """
        )
    with col2:
        st.markdown("### 🛠️ Technology used")
        st.markdown(
            """
            - **Python** — core language
            - **Streamlit** — web interface
            - **SQLite** — local database
            - **Pandas** — data analysis
            - **scikit-learn** — AI predictions
            """
        )

    st.success("Use the sidebar to add data, view analytics, run predictions, or download reports.")


# ---------------------------------------------------------------------------
# Sidebar navigation (st.navigation avoids duplicate auto pages menu)
# ---------------------------------------------------------------------------
# Each page needs a unique url_path (all modules use render(), so paths must be set explicitly)
pages = [
    st.Page(render_home, title="Home", icon="🏠", url_path="home", default=True),
    st.Page(add_data.render, title="Add Daily Data", icon="➕", url_path="add-data"),
    st.Page(dashboard.render, title="Dashboard", icon="📊", url_path="dashboard"),
    st.Page(prediction_page.render, title="AI Prediction", icon="🤖", url_path="prediction"),
    st.Page(reports.render, title="Reports", icon="📋", url_path="reports"),
]

navigation = st.navigation(pages)
navigation.run()
