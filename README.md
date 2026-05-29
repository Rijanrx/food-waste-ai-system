# AI-Based Smart Food Waste Reduction System for University Cafeterias

**Subtitle:** Smart Prediction for Sustainable Dining

A final-year style **Streamlit** web application that helps university cafeterias reduce food waste using historical meal data and **machine learning** predictions. Everything runs **locally** on your computer—no cloud required.

---

## Purpose

University cafeterias often prepare more food than students buy, which leads to daily waste. This system:

- Collects daily cafeteria data (meals prepared, sold, wasted, attendance)
- Stores records in a local **SQLite** database
- Shows analytics on a **dashboard**
- Uses **scikit-learn** to predict tomorrow's meal demand
- Warns when waste risk is high
- Generates **sustainability reports** for presentations

---

## Features

| Feature | Description |
|--------|-------------|
| Home page | Project overview, sustainability message, quick metrics |
| Add Daily Data | Form to log breakfast/lunch/dinner records |
| Dashboard | Charts for waste, meal types, attendance, prepared vs sold |
| AI Prediction | Predict tomorrow's preparation and waste risk |
| Reports | Insights, best/worst days, CSV download |

---

## Technology Stack

- **Python 3.10+**
- **Streamlit** — web UI
- **SQLite** — `cafeteria.db` database
- **Pandas** — data handling
- **Matplotlib** — (available for extensions; charts use Streamlit)
- **scikit-learn** — Random Forest demand prediction

---

## Project Structure

```
food-waste-ai-system/
│
├── app.py                 # Main entry — run this file
├── database.py            # SQLite setup and queries
├── prediction.py          # ML training and prediction
├── utils.py               # Helpers (waste %, theme, charts)
├── requirements.txt
├── README.md
│
├── data/                  # Optional CSV exports / extra data
├── models/                # Saved ML model (auto-created)
│
└── pages/
    ├── add_data.py        # Add daily records form
    ├── dashboard.py       # Analytics dashboard
    ├── prediction_page.py # AI prediction UI
    └── reports.py         # Report and CSV download
```

---

## Installation

1. **Clone or download** this project folder.

2. **Open a terminal** in the project folder:

   ```bash
   cd food-waste-ai-system
   ```

3. **Create a virtual environment** (recommended):

   ```bash
   python -m venv venv
   ```

   **Windows (PowerShell):**

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   **Mac/Linux:**

   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

```bash
streamlit run app.py
```

Your browser will open at `http://localhost:8501`.

- On **first run**, sample data is loaded automatically so you can demo the dashboard and AI prediction immediately.
- Use the **sidebar** to navigate: Home, Add Daily Data, Dashboard, AI Prediction, Reports.

---

## Database

- File: `cafeteria.db` (created in the project root)
- Table: `food_records`
- Columns: date, meal type, prepared/sold/waste quantities, attendance, special event, day of week, notes

---

## AI Model (Simple Explanation)

1. Reads historical records from SQLite
2. Encodes meal type, day of week, and special event
3. Trains a **Random Forest** to predict `prepared_quantity`
4. Estimates waste from your past waste rate
5. Shows **high waste risk** if estimated waste ≥ 12 meals

Add more real cafeteria data over time to improve predictions.

---

## GitHub Ready

1. Initialize git (after installing [Git](https://git-scm.com/)):

   ```bash
   git init
   git add .
   git commit -m "Initial commit: Food Waste AI System"
   ```

2. Create a repository on GitHub and push.

`.gitignore` excludes `venv/`, `cafeteria.db`, and trained model files.

---

## Presentation Tips (For Professors)

1. Start on **Home** — explain sustainability goal
2. Show **Dashboard** with sample charts
3. Open **AI Prediction** — predict tomorrow's lunch
4. Add one record in **Add Daily Data**
5. Open **Reports** — download CSV

---

## Author Notes

Built for educational use: clean code, comments, and a structure easy to explain in a final-year viva.

**License:** Educational / academic use.
