# Study Session Focus Classifier

A production-ready full-stack machine learning web application that classifies a study session as `Focused`, `Passive`, or `Distracted`.

The project combines:

- A synthetic dataset generator and `RandomForestClassifier`
- A Flask backend with a `/api/predict` endpoint
- A React + Vite frontend served directly by Flask
- A single-service deployment setup for Render

## Project Structure

```text
project/
├── app.py
├── requirements.txt
├── README.md
├── backend/
│   ├── app.py
│   ├── model.pkl
│   └── train_model.py
└── frontend/
    ├── dist/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.jsx
        ├── main.jsx
        └── styles.css
```

## Features

- Synthetic dataset generation based on study behavior metrics
- Derived features:
  - `focus_ratio = study_time / (study_time + social_media_time)`
  - `interruption_rate = interruptions / session_length`
- Classification labels:
  - `Focused`
  - `Passive`
  - `Distracted`
- Prediction confidence from `predict_proba`
- Focus score from `0` to `100`
- Suggestions to improve the next study session
- Built-in probability chart on the frontend
- React frontend served by Flask with no separate frontend port in production

## Tech Stack

- Backend: Flask, Flask-CORS, scikit-learn, pandas, numpy
- Frontend: React, Vite
- Deployment: Gunicorn + Render

## Local Setup

### Fastest way

If you just want to open the app locally, run:

```bash
chmod +x start_local.sh
./start_local.sh
```

Then open `http://127.0.0.1:5000`.

The script will:

- create a Python 3.11 virtual environment if needed
- install backend dependencies if missing
- train the model if `backend/model.pkl` is missing
- install frontend packages if missing
- build the React app if `frontend/dist` is missing
- start the Flask server

### Manual setup

### 1. Create and activate a virtual environment

Python `3.11` is the safest local choice for the pinned ML dependency versions in this project.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 2. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 3. Train the machine learning model

```bash
python3 backend/train_model.py
```

This generates `backend/model.pkl`.

### 4. Install frontend dependencies

```bash
cd frontend
npm install
```

### 5. Build the frontend

```bash
npm run build
cd ..
```

The React production build will be written to `frontend/dist`.

### 6. Run the Flask app

```bash
python3 app.py
```

The app will start on `http://127.0.0.1:5000`.

## API

### `POST /api/predict`

Request body:

```json
{
  "study_time": 90,
  "social_media_time": 20,
  "interruptions": 3,
  "unlocks": 8,
  "session_length": 120
}
```

Example response:

```json
{
  "prediction": "Focused",
  "confidence": 96.4,
  "focus_score": 88,
  "suggestions": [
    "You are in a strong focus zone. Keep the current setup and protect this routine."
  ],
  "features": {
    "focus_ratio": 0.818,
    "interruption_rate": 0.025
  },
  "probabilities": {
    "Distracted": 0.8,
    "Focused": 96.4,
    "Passive": 2.8
  }
}
```

## Development Notes

- The Flask backend serves the frontend build from `frontend/dist`
- The root route `/` serves `index.html`
- The API endpoint is available at `/api/predict`
- A catch-all route returns static assets or falls back to `index.html`

## Render Deployment

Deploy this app as a **single web service** on Render.

### Build Command

```bash
pip install -r requirements.txt && python3 backend/train_model.py && cd frontend && npm install && npm run build
```

### Start Command

```bash
gunicorn app:app
```

## Deployment Flow

1. Render installs Python dependencies from `requirements.txt`
2. The model is trained and saved to `backend/model.pkl`
3. React is built and the production assets are written to `frontend/dist`
4. Gunicorn starts the Flask app from `app.py`
5. Flask serves both the API and the frontend

## Notes

- If `frontend/dist` does not exist, Flask returns a helpful message at `/`
- If `backend/model.pkl` does not exist, train the model before starting the app
- The frontend uses relative API requests so the same code works locally and on Render
