from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import numpy as np
import time

from features import extract_features
from model import load_model, predict_emotion

# ── Globals ────────────────────────────────────────────────────────────────────
ml_model = None
ALLOWED_TYPES = {"audio/wav", "audio/wave", "audio/x-wav", "audio/mpeg",
                 "audio/mp3", "audio/ogg", "audio/webm", "application/octet-stream"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# ── Lifespan (load model on startup) ──────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global ml_model
    print("[startup] Loading emotion model...")
    ml_model = load_model()
    print("[startup] Model ready ✓")
    yield
    print("[shutdown] Cleaning up...")


# ── App ────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Voice Emotion Detection API",
    description="Detects emotions from audio using MFCC + MLP — SDG 3: Good Health & Well-being",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "model_loaded": ml_model is not None,
        "message": "Voice Emotion Detection API is running"
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Accepts an audio file and returns detected emotion + confidence scores.

    - **file**: Audio file (.wav, .mp3, .ogg, .webm)

    Returns:
    ```json
    {
      "emotion": "happy",
      "emoji": "😄",
      "confidence": 0.87,
      "all_scores": { "neutral": 0.02, "happy": 0.87, ... },
      "processing_time_ms": 142
    }
    ```
    """
    if ml_model is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet. Try again in a moment.")

    # Validate file type
    content_type = file.content_type or ""
    if content_type not in ALLOWED_TYPES:
        # Be lenient — browsers sometimes send wrong MIME for webm/wav
        if not file.filename.lower().endswith((".wav", ".mp3", ".ogg", ".webm", ".m4a")):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {content_type}. Use .wav, .mp3, .ogg, or .webm"
            )

    # Read file bytes
    audio_bytes = await file.read()

    # Validate file size
    if len(audio_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Max size is 10MB.")

    if len(audio_bytes) < 1000:
        raise HTTPException(status_code=400, detail="Audio file too short or empty.")

    # Extract features + predict
    try:
        start = time.time()
        features = extract_features(audio_bytes)
        result = predict_emotion(ml_model, features)
        elapsed_ms = round((time.time() - start) * 1000, 1)

        return {
            **result,
            "processing_time_ms": elapsed_ms,
            "filename": file.filename
        }

    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Could not process audio: {str(e)}. Ensure the file is a valid audio format."
        )


@app.get("/emotions")
async def list_emotions():
    """Returns all supported emotion labels."""
    from model import EMOTIONS, EMOTION_EMOJIS
    return {
        "emotions": [
            {"label": label, "emoji": EMOTION_EMOJIS[label]}
            for label in EMOTIONS.values()
        ]
    }