import os
import numpy as np
import joblib
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Emotion labels (RAVDESS mapping)
EMOTIONS = {
    0: "neutral",
    1: "calm",
    2: "happy",
    3: "sad",
    4: "angry",
    5: "fearful",
    6: "disgust",
    7: "surprised"
}

EMOTION_EMOJIS = {
    "neutral":   "😐",
    "calm":      "😌",
    "happy":     "😄",
    "sad":       "😢",
    "angry":     "😠",
    "fearful":   "😨",
    "disgust":   "🤢",
    "surprised": "😲"
}

MODEL_PATH = os.path.join(os.path.dirname(__file__), "emotion_model.pkl")


def build_demo_model() -> Pipeline:
    """
    Build a dummy model for testing before training on RAVDESS.
    Replace this with your actual trained model.
    """
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", MLPClassifier(
            hidden_layer_sizes=(256, 128, 64),
            activation="relu",
            solver="adam",
            max_iter=500,
            random_state=42
        ))
    ])

    # Train on random data so it has the right shape (for demo only)
    # In production: replace with real RAVDESS features
    np.random.seed(42)
    X_dummy = np.random.randn(800, 240).astype(np.float32)
    y_dummy = np.repeat(np.arange(8), 100)
    model.fit(X_dummy, y_dummy)

    joblib.dump(model, MODEL_PATH)
    print(f"[model] Demo model saved to {MODEL_PATH}")
    return model


def load_model() -> Pipeline:
    """Load model from disk, or create demo model if not found."""
    if os.path.exists(MODEL_PATH):
        print(f"[model] Loading model from {MODEL_PATH}")
        return joblib.load(MODEL_PATH)
    else:
        print("[model] No model found — building demo model. Train on RAVDESS for real predictions.")
        return build_demo_model()


def predict_emotion(model: Pipeline, features: np.ndarray) -> dict:
    """
    Run prediction and return emotion + confidence scores.
    
    Args:
        model: Loaded sklearn pipeline
        features: numpy array of shape (1, 240)
    
    Returns:
        {
          emotion: str,
          emoji: str,
          confidence: float (0-1),
          all_scores: { emotion_name: probability }
        }
    """
    proba = model.predict_proba(features)[0]  # shape: (8,)
    predicted_idx = int(np.argmax(proba))
    predicted_emotion = EMOTIONS[predicted_idx]
    confidence = float(proba[predicted_idx])

    all_scores = {
        EMOTIONS[i]: round(float(proba[i]), 4)
        for i in range(len(EMOTIONS))
    }

    return {
        "emotion": predicted_emotion,
        "emoji": EMOTION_EMOJIS[predicted_emotion],
        "confidence": round(confidence, 4),
        "all_scores": all_scores
    }