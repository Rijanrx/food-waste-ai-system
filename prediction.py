"""
prediction.py — Simple ML model to predict tomorrow's meal preparation.

Uses scikit-learn RandomForestRegressor on historical cafeteria data.
Model is saved to models/demand_model.joblib after training.
"""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

import database
from utils import records_to_dataframe

MODEL_PATH = Path(__file__).parent / "models" / "demand_model.joblib"

# Minimum records needed before training
MIN_TRAINING_ROWS = 5

# Waste risk threshold (meals) — above this = high risk warning
WASTE_RISK_THRESHOLD = 12


def _encode_features(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """
    Encode categorical columns (meal_type, day_of_week, special_event).
    Returns feature matrix and encoders for prediction time.
    """
    encoders = {}
    feature_df = df.copy()

    for col in ["meal_type", "day_of_week", "special_event"]:
        le = LabelEncoder()
        feature_df[col + "_code"] = le.fit_transform(feature_df[col].astype(str))
        encoders[col] = le

    X = feature_df[
        ["meal_type_code", "student_attendance", "day_of_week_code", "special_event_code"]
    ]
    return X, encoders


def train_model() -> dict:
    """
    Train the model on all food_records.
    Returns dict with success, metrics, and message.
    """
    records = database.get_all_records()
    if len(records) < MIN_TRAINING_ROWS:
        return {
            "success": False,
            "message": f"Need at least {MIN_TRAINING_ROWS} records to train. Add more data.",
            "accuracy": 0.0,
            "mae": 0.0,
        }

    df = records_to_dataframe(records)
    X, encoders = _encode_features(df)
    y = df["prepared_quantity"]

    # Small datasets: train on all data, estimate accuracy with train score
    if len(df) < 10:
        model = RandomForestRegressor(n_estimators=50, random_state=42)
        model.fit(X, y)
        preds = model.predict(X)
        mae = mean_absolute_error(y, preds)
        r2 = r2_score(y, preds) if len(y) > 1 else 0.0
    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)
        preds = model.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        r2 = r2_score(y_test, preds)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "encoders": encoders}, MODEL_PATH)

    # Accuracy shown as R² scaled to percentage (capped 0–100)
    accuracy_pct = max(0.0, min(100.0, r2 * 100))

    return {
        "success": True,
        "message": "Model trained successfully.",
        "accuracy": round(accuracy_pct, 1),
        "mae": round(mae, 1),
        "r2": round(r2, 3),
    }


def load_model() -> dict | None:
    """Load saved model bundle or None if missing."""
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


def get_model_accuracy() -> float:
    """Return stored model accuracy (R² %) or 0 if not trained."""
    bundle = load_model()
    if bundle is None:
        result = train_model()
        return result.get("accuracy", 0.0)
    # Recompute quick accuracy from current data
    result = train_model()
    return result.get("accuracy", 0.0)


def _safe_encode(le: LabelEncoder, value: str) -> int:
    """Encode a value; use 0 if unseen during training."""
    if value in le.classes_:
        return int(le.transform([value])[0])
    return 0


def predict_prepared_quantity(
    meal_type: str,
    student_attendance: int,
    day_of_week: str,
    special_event: str,
) -> dict:
    """
    Predict prepared quantity for the next meal.
    Also estimates waste and risk level.
    """
    train_result = train_model()
    if not train_result["success"]:
        return {
            "success": False,
            "message": train_result["message"],
            "predicted_prepared": 0,
            "predicted_waste": 0,
            "waste_risk": "unknown",
            "recommendation": "Add more historical data first.",
            "confidence_note": "Not enough data for reliable prediction.",
            "accuracy": 0.0,
        }

    bundle = load_model()
    model = bundle["model"]
    encoders = bundle["encoders"]

    row = pd.DataFrame(
        [
            {
                "meal_type_code": _safe_encode(encoders["meal_type"], meal_type),
                "student_attendance": student_attendance,
                "day_of_week_code": _safe_encode(encoders["day_of_week"], day_of_week),
                "special_event_code": _safe_encode(
                    encoders["special_event"], special_event
                ),
            }
        ]
    )

    predicted = int(round(float(model.predict(row)[0])))
    predicted = max(predicted, 1)

    # Estimate waste from historical average waste rate for this meal type
    df = records_to_dataframe(database.get_all_records())
    meal_df = df[df["meal_type"] == meal_type]
    if len(meal_df) > 0:
        avg_waste_rate = meal_df["waste_quantity"].sum() / max(
            meal_df["prepared_quantity"].sum(), 1
        )
    else:
        avg_waste_rate = df["waste_quantity"].sum() / max(df["prepared_quantity"].sum(), 1)

    predicted_waste = int(round(predicted * avg_waste_rate))
    predicted_sold = max(predicted - predicted_waste, 0)

    if predicted_waste >= WASTE_RISK_THRESHOLD:
        waste_risk = "high"
        risk_message = "High waste risk tomorrow"
    else:
        waste_risk = "low"
        risk_message = "Normal preparation level"

    # Simple recommendation text for cafeteria staff
    avg_prepared = int(meal_df["prepared_quantity"].mean()) if len(meal_df) > 0 else predicted
    if predicted > avg_prepared:
        reduce_pct = min(15, int(((predicted - avg_prepared) / max(avg_prepared, 1)) * 100))
        portion_tip = f"Consider reducing staple portions by about {reduce_pct}%."
    else:
        portion_tip = "Preparation level looks balanced with past trends."

    recommendation = (
        f"Prepare approximately {predicted} {meal_type} meals tomorrow. "
        f"Expected sold: ~{predicted_sold}. {portion_tip} "
        f"Expected waste risk: {waste_risk}."
    )

    confidence = (
        f"Model confidence is based on {len(df)} historical records "
        f"(approx. accuracy: {train_result['accuracy']:.1f}%). "
        "Predictions improve as you add more daily data."
    )

    return {
        "success": True,
        "message": risk_message,
        "predicted_prepared": predicted,
        "predicted_waste": predicted_waste,
        "predicted_sold": predicted_sold,
        "waste_risk": waste_risk,
        "recommendation": recommendation,
        "confidence_note": confidence,
        "accuracy": train_result["accuracy"],
    }
