from __future__ import annotations

from pathlib import Path
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split


RANDOM_SEED = 42
MODEL_PATH = Path(__file__).resolve().parent / "model.pkl"


def build_synthetic_dataset(size: int = 2500) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)

    session_length = rng.integers(25, 241, size=size)
    study_share = rng.beta(4.5, 2.2, size=size)
    study_time = np.clip((session_length * study_share).round(), 5, None).astype(int)

    remaining_time = np.maximum(session_length - study_time, 0)
    social_noise = rng.normal(0, 12, size=size)
    social_media_time = np.clip((remaining_time * rng.uniform(0.35, 1.2, size=size) + social_noise).round(), 0, None).astype(int)

    interruptions = np.clip(
        rng.poisson(lam=np.maximum((1 - study_share) * 7, 0.3), size=size),
        0,
        18,
    ).astype(int)

    unlocks = np.clip(
        (interruptions * rng.uniform(1.5, 3.2, size=size) + rng.normal(4, 3, size=size)).round(),
        0,
        45,
    ).astype(int)

    dataset = pd.DataFrame(
        {
            "study_time": study_time,
            "social_media_time": social_media_time,
            "interruptions": interruptions,
            "unlocks": unlocks,
            "session_length": session_length,
        }
    )
    return add_features_and_labels(dataset)


def add_features_and_labels(frame: pd.DataFrame) -> pd.DataFrame:
    enriched = frame.copy()
    total_attention_time = enriched["study_time"] + enriched["social_media_time"]
    enriched["focus_ratio"] = np.where(total_attention_time > 0, enriched["study_time"] / total_attention_time, 0.0)
    enriched["interruption_rate"] = np.where(
        enriched["session_length"] > 0,
        enriched["interruptions"] / enriched["session_length"],
        0.0,
    )

    focused_mask = (enriched["focus_ratio"] > 0.7) & (enriched["interruptions"] < 5)
    passive_mask = enriched["focus_ratio"].between(0.4, 0.7, inclusive="both")
    enriched["label"] = np.select(
        [focused_mask, passive_mask],
        ["Focused", "Passive"],
        default="Distracted",
    )
    return enriched


def train_model() -> None:
    dataset = build_synthetic_dataset()
    feature_columns = [
        "study_time",
        "social_media_time",
        "interruptions",
        "unlocks",
        "session_length",
        "focus_ratio",
        "interruption_rate",
    ]

    x_train, x_test, y_train, y_test = train_test_split(
        dataset[feature_columns],
        dataset["label"],
        test_size=0.2,
        random_state=RANDOM_SEED,
        stratify=dataset["label"],
    )

    model = RandomForestClassifier(
        n_estimators=250,
        max_depth=12,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=RANDOM_SEED,
    )
    model.fit(x_train, y_train)

    predictions = model.predict(x_test)
    print("Model evaluation:")
    print(classification_report(y_test, predictions))

    payload = {
        "model": model,
        "feature_columns": feature_columns,
        "labels": sorted(dataset["label"].unique().tolist()),
    }
    with MODEL_PATH.open("wb") as model_file:
        pickle.dump(payload, model_file)

    print(f"Saved trained model to {MODEL_PATH}")


if __name__ == "__main__":
    train_model()
