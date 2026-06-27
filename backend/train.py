"""
train.py — Train MLP on RAVDESS dataset

Usage:
  1. Download RAVDESS: https://zenodo.org/record/1188976
  2. Extract to a folder, e.g. ./ravdess_data/
  3. Run: python train.py --data_dir ./ravdess_data

RAVDESS filename format:
  03-01-05-01-02-01-12.wav
  Modality-Vocal-Emotion-Intensity-Statement-Repetition-Actor
  Emotion codes: 01=neutral, 02=calm, 03=happy, 04=sad,
                 05=angry, 06=fearful, 07=disgust, 08=surprised
"""

import os
import glob
import argparse
import numpy as np
import joblib
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

from features import extract_features

# RAVDESS emotion code → index
RAVDESS_EMOTION_MAP = {
    "01": 0,  # neutral
    "02": 1,  # calm
    "03": 2,  # happy
    "04": 3,  # sad
    "05": 4,  # angry
    "06": 5,  # fearful
    "07": 6,  # disgust
    "08": 7,  # surprised
}

EMOTION_NAMES = ["neutral", "calm", "happy", "sad", "angry", "fearful", "disgust", "surprised"]


def load_ravdess(data_dir: str):
    """Walk RAVDESS directory, extract features and labels."""
    X, y = [], []
    files = glob.glob(os.path.join(data_dir, "**", "*.wav"), recursive=True)

    if not files:
        raise FileNotFoundError(f"No .wav files found in {data_dir}")

    print(f"Found {len(files)} audio files. Extracting features...")

    for i, filepath in enumerate(files):
        filename = os.path.basename(filepath)
        parts = filename.replace(".wav", "").split("-")

        if len(parts) < 7:
            continue  # skip non-RAVDESS files

        emotion_code = parts[2]
        if emotion_code not in RAVDESS_EMOTION_MAP:
            continue

        try:
            with open(filepath, "rb") as f:
                audio_bytes = f.read()
            features = extract_features(audio_bytes)
            X.append(features[0])
            y.append(RAVDESS_EMOTION_MAP[emotion_code])

            if (i + 1) % 100 == 0:
                print(f"  Processed {i + 1}/{len(files)} files...")

        except Exception as e:
            print(f"  Skipping {filename}: {e}")

    return np.array(X, dtype=np.float32), np.array(y, dtype=int)


def train(data_dir: str, output_path: str = "emotion_model.pkl"):
    X, y = load_ravdess(data_dir)
    print(f"\nDataset: {X.shape[0]} samples, {X.shape[1]} features, {len(set(y))} classes")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", MLPClassifier(
            hidden_layer_sizes=(256, 128, 64),
            activation="relu",
            solver="adam",
            max_iter=500,
            early_stopping=True,
            validation_fraction=0.1,
            random_state=42,
            verbose=True
        ))
    ])

    print("\nTraining model...")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nTest Accuracy: {acc * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=EMOTION_NAMES))

    joblib.dump(model, output_path)
    print(f"\nModel saved to: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", type=str, required=True, help="Path to RAVDESS dataset folder")
    parser.add_argument("--output", type=str, default="emotion_model.pkl", help="Output model path")
    args = parser.parse_args()
    train(args.data_dir, args.output)