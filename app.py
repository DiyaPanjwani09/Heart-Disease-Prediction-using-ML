from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"


def load_artifact(filename):
    return joblib.load(MODEL_DIR / filename)


model = load_artifact("KNN_heart.pkl")
scaler = load_artifact("scaler.pkl")
columns = load_artifact("columns.pkl")

app = Flask(__name__)


NUMERIC_FIELDS = {
    "Age": (1, 120),
    "RestingBP": (40, 250),
    "Cholesterol": (0, 700),
    "FastingBS": (0, 1),
    "MaxHR": (40, 250),
    "Oldpeak": (-5, 10),
}


def parse_number(payload, field):
    if field not in payload:
        raise ValueError(f"{field} is required.")

    try:
        value = float(payload[field])
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a number.") from None

    low, high = NUMERIC_FIELDS[field]
    if value < low or value > high:
        raise ValueError(f"{field} must be between {low} and {high}.")

    if field in {"Age", "RestingBP", "Cholesterol", "FastingBS", "MaxHR"}:
        return int(value)
    return value


def build_feature_frame(payload):
    features = {column: 0 for column in columns}

    for field in NUMERIC_FIELDS:
        features[field] = parse_number(payload, field)

    if payload.get("Sex") == "M":
        features["Sex_M"] = 1
    elif payload.get("Sex") != "F":
        raise ValueError("Sex is required.")

    chest_pain = payload.get("ChestPainType")
    if chest_pain not in {"ASY", "ATA", "NAP", "TA"}:
        raise ValueError("Chest pain type is required.")
    if chest_pain != "ASY":
        features[f"ChestPainType_{chest_pain}"] = 1

    resting_ecg = payload.get("RestingECG")
    if resting_ecg not in {"LVH", "Normal", "ST"}:
        raise ValueError("Resting ECG is required.")
    if resting_ecg != "LVH":
        features[f"RestingECG_{resting_ecg}"] = 1

    exercise_angina = payload.get("ExerciseAngina")
    if exercise_angina == "Y":
        features["ExerciseAngina_Y"] = 1
    elif exercise_angina != "N":
        raise ValueError("Exercise angina is required.")

    st_slope = payload.get("ST_Slope")
    if st_slope not in {"Down", "Flat", "Up"}:
        raise ValueError("ST slope is required.")
    if st_slope != "Down":
        features[f"ST_Slope_{st_slope}"] = 1

    return pd.DataFrame([[features[column] for column in columns]], columns=columns)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/predict")
def predict():
    try:
        feature_frame = build_feature_frame(request.get_json(force=True))
        scaled_features = scaler.transform(feature_frame)
        prediction = int(model.predict(scaled_features)[0])

        probability = None
        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba(scaled_features)[0]
            class_index = list(model.classes_).index(prediction)
            probability = round(float(probabilities[class_index]) * 100, 1)

        result = {
            "prediction": prediction,
            "label": "Higher heart disease risk" if prediction == 1 else "Lower heart disease risk",
            "probability": probability,
            "message": (
                "The model found patterns associated with heart disease risk."
                if prediction == 1
                else "The model found fewer patterns associated with heart disease risk."
            ),
        }
        return jsonify(result)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction failed. Please check the inputs and model files."}), 500


if __name__ == "__main__":
    app.run(debug=True)
