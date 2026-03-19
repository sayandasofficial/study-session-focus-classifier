from __future__ import annotations

import os
import pickle
from pathlib import Path

import numpy as np
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.pkl"
FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist"

app = Flask(__name__, static_folder=str(FRONTEND_DIST), static_url_path="")
CORS(app, resources={r"/api/*": {"origins": "*"}})


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Expected trained model at {MODEL_PATH}. Run `python3 backend/train_model.py` first."
        )

    with MODEL_PATH.open("rb") as model_file:
        return pickle.load(model_file)


MODEL_BUNDLE = load_model()
MODEL = MODEL_BUNDLE["model"]
FEATURE_COLUMNS = MODEL_BUNDLE["feature_columns"]
LABELS = MODEL_BUNDLE["labels"]


def compute_features(payload: dict[str, float]) -> dict[str, float]:
    study_time = float(payload["study_time"])
    social_media_time = float(payload["social_media_time"])
    interruptions = float(payload["interruptions"])
    unlocks = float(payload["unlocks"])
    session_length = float(payload["session_length"])

    total_attention_time = study_time + social_media_time
    focus_ratio = study_time / total_attention_time if total_attention_time > 0 else 0.0
    interruption_rate = interruptions / session_length if session_length > 0 else 0.0

    return {
        "study_time": study_time,
        "social_media_time": social_media_time,
        "interruptions": interruptions,
        "unlocks": unlocks,
        "session_length": session_length,
        "focus_ratio": focus_ratio,
        "interruption_rate": interruption_rate,
    }


def calculate_focus_score(features: dict[str, float]) -> int:
    score = 100
    score -= min(features["social_media_time"] * 0.7, 25)
    score -= min(features["interruptions"] * 3.5, 25)
    score -= min(features["unlocks"] * 0.8, 15)
    score += min(features["focus_ratio"] * 30, 30)
    score -= min(features["interruption_rate"] * 200, 20)
    return max(0, min(100, round(score)))


def build_suggestions(features: dict[str, float], prediction: str) -> list[str]:
    suggestions: list[str] = []

    if prediction == "Focused":
        suggestions.append("You are in a strong focus zone. Keep the current setup and protect this routine.")
    if features["social_media_time"] > 20:
        suggestions.append("Reduce social app usage during the session by using app timers or focus mode.")
    if features["interruptions"] >= 5:
        suggestions.append("Try a quieter environment or a Do Not Disturb window to cut interruptions.")
    if features["unlocks"] >= 10:
        suggestions.append("Place your phone out of reach or use grayscale mode to reduce repeated unlocks.")
    if features["focus_ratio"] < 0.5:
        suggestions.append("Shorten the session into 25-minute blocks so study time stays ahead of distractions.")
    if features["session_length"] > 120:
        suggestions.append("Add a planned break midway through long sessions to keep your attention steady.")

    if not suggestions:
        suggestions.append("Your habits look balanced. Keep tracking sessions and iterate on what already works.")

    return suggestions[:3]


@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True) or {}
    required_fields = [
        "study_time",
        "social_media_time",
        "interruptions",
        "unlocks",
        "session_length",
    ]

    missing_fields = [field for field in required_fields if field not in payload]
    if missing_fields:
        return jsonify({"error": f"Missing required fields: {', '.join(missing_fields)}"}), 400

    try:
        features = compute_features(payload)
    except (TypeError, ValueError, ZeroDivisionError):
        return jsonify({"error": "All input fields must be numeric values."}), 400

    if any(value < 0 for value in features.values()):
        return jsonify({"error": "Input values must be non-negative."}), 400

    model_input = np.array([[features[column] for column in FEATURE_COLUMNS]])
    predicted_label = MODEL.predict(model_input)[0]
    probabilities = MODEL.predict_proba(model_input)[0]
    confidence = float(np.max(probabilities))
    probability_breakdown = {
        label: round(float(probabilities[index]) * 100, 2)
        for index, label in enumerate(MODEL.classes_)
    }

    return jsonify(
        {
            "prediction": predicted_label,
            "confidence": round(confidence * 100, 2),
            "focus_score": calculate_focus_score(features),
            "suggestions": build_suggestions(features, predicted_label),
            "features": {
                "focus_ratio": round(features["focus_ratio"], 3),
                "interruption_rate": round(features["interruption_rate"], 3),
            },
            "probabilities": probability_breakdown,
        }
    )


@app.get("/")
def serve_index():
    index_path = FRONTEND_DIST / "index.html"
    if index_path.exists():
        return send_from_directory(app.static_folder, "index.html")
    return jsonify(
        {
            "message": "Frontend build not found. Run `npm install && npm run build` inside the frontend directory."
        }
    )


@app.route("/<path:path>")
def static_proxy(path: str):
    requested_path = FRONTEND_DIST / path
    if requested_path.exists():
        return send_from_directory(app.static_folder, path)

    index_path = FRONTEND_DIST / "index.html"
    if index_path.exists():
        return send_from_directory(app.static_folder, "index.html")
    return jsonify({"error": f"Asset `{path}` not found and frontend build is unavailable."}), 404


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
