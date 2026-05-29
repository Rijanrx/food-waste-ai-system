"""
database.py — SQLite storage for cafeteria food records.

Database file: cafeteria.db (created in the project root on first run).
Table: food_records
"""

import sqlite3
from pathlib import Path
from typing import Any

# Path to the SQLite database file
DB_PATH = Path(__file__).parent / "cafeteria.db"


def get_connection() -> sqlite3.Connection:
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_table() -> None:
    """Create the food_records table if it does not exist."""
    query = """
    CREATE TABLE IF NOT EXISTS food_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        meal_type TEXT NOT NULL,
        prepared_quantity INTEGER NOT NULL,
        sold_quantity INTEGER NOT NULL,
        waste_quantity INTEGER NOT NULL,
        student_attendance INTEGER NOT NULL,
        special_event TEXT DEFAULT 'None',
        day_of_week TEXT NOT NULL,
        notes TEXT DEFAULT ''
    );
    """
    with get_connection() as conn:
        conn.execute(query)
        conn.commit()


def insert_record(
    date: str,
    meal_type: str,
    prepared_quantity: int,
    sold_quantity: int,
    waste_quantity: int,
    student_attendance: int,
    special_event: str,
    day_of_week: str,
    notes: str = "",
) -> int:
    """Insert one cafeteria record. Returns the new row id."""
    query = """
    INSERT INTO food_records (
        date, meal_type, prepared_quantity, sold_quantity,
        waste_quantity, student_attendance, special_event,
        day_of_week, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """
    with get_connection() as conn:
        cursor = conn.execute(
            query,
            (
                date,
                meal_type,
                prepared_quantity,
                sold_quantity,
                waste_quantity,
                student_attendance,
                special_event,
                day_of_week,
                notes,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def get_all_records() -> list[dict[str, Any]]:
    """Return all records as a list of dictionaries."""
    query = "SELECT * FROM food_records ORDER BY date ASC, id ASC;"
    with get_connection() as conn:
        rows = conn.execute(query).fetchall()
    return [dict(row) for row in rows]


def get_total_waste() -> int:
    """Sum of all waste_quantity values."""
    query = "SELECT COALESCE(SUM(waste_quantity), 0) AS total FROM food_records;"
    with get_connection() as conn:
        row = conn.execute(query).fetchone()
    return int(row["total"])


def get_dashboard_summary() -> dict[str, Any]:
    """
    Summary statistics for the home page and dashboard.
    Returns totals, averages, and record count.
    """
    query = """
    SELECT
        COUNT(*) AS record_count,
        COALESCE(SUM(waste_quantity), 0) AS total_waste,
        COALESCE(SUM(prepared_quantity), 0) AS total_prepared,
        COALESCE(SUM(sold_quantity), 0) AS total_sold,
        COALESCE(AVG(waste_quantity), 0) AS avg_waste,
        COALESCE(AVG(student_attendance), 0) AS avg_attendance
    FROM food_records;
    """
    with get_connection() as conn:
        row = conn.execute(query).fetchone()

    return {
        "record_count": int(row["record_count"]),
        "total_waste": int(row["total_waste"]),
        "total_prepared": int(row["total_prepared"]),
        "total_sold": int(row["total_sold"]),
        "avg_waste": round(float(row["avg_waste"]), 1),
        "avg_attendance": round(float(row["avg_attendance"]), 1),
    }


def seed_sample_data() -> int:
    """
    Insert sample records for demos and model training.
    Skips seeding if data already exists. Returns number of rows inserted.
    """
    if get_dashboard_summary()["record_count"] > 0:
        return 0

    samples = [
        ("2025-05-01", "breakfast", 80, 72, 8, 320, "None", "Thursday", "Normal day"),
        ("2025-05-01", "lunch", 150, 138, 12, 450, "None", "Thursday", ""),
        ("2025-05-01", "dinner", 120, 105, 15, 380, "None", "Thursday", ""),
        ("2025-05-02", "breakfast", 85, 78, 7, 340, "None", "Friday", ""),
        ("2025-05-02", "lunch", 160, 152, 8, 480, "Sports Day", "Friday", "Higher turnout"),
        ("2025-05-02", "dinner", 110, 100, 10, 400, "Sports Day", "Friday", ""),
        ("2025-05-03", "breakfast", 70, 65, 5, 280, "None", "Saturday", "Weekend"),
        ("2025-05-03", "lunch", 130, 118, 12, 350, "None", "Saturday", ""),
        ("2025-05-03", "dinner", 100, 92, 8, 300, "None", "Saturday", ""),
        ("2025-05-05", "breakfast", 90, 82, 8, 360, "None", "Monday", ""),
        ("2025-05-05", "lunch", 155, 145, 10, 470, "None", "Monday", ""),
        ("2025-05-05", "dinner", 125, 115, 10, 420, "None", "Monday", ""),
        ("2025-05-06", "breakfast", 88, 80, 8, 350, "None", "Tuesday", ""),
        ("2025-05-06", "lunch", 165, 155, 10, 490, "Guest Lecture", "Tuesday", ""),
        ("2025-05-06", "dinner", 115, 108, 7, 410, "None", "Tuesday", ""),
        ("2025-05-07", "breakfast", 92, 85, 7, 370, "None", "Wednesday", ""),
        ("2025-05-07", "lunch", 170, 160, 10, 500, "Cultural Event", "Wednesday", "Busy cafeteria"),
        ("2025-05-07", "dinner", 130, 120, 10, 440, "Cultural Event", "Wednesday", ""),
        ("2025-05-08", "breakfast", 86, 79, 7, 345, "None", "Thursday", ""),
        ("2025-05-08", "lunch", 158, 148, 10, 465, "None", "Thursday", ""),
        ("2025-05-08", "dinner", 118, 110, 8, 395, "None", "Thursday", ""),
    ]

    for row in samples:
        insert_record(*row)

    return len(samples)


# Initialize database when this module is imported
create_table()
