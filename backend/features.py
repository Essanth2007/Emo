import numpy as np
import librosa
import soundfile as sf
import io


def extract_features(audio_bytes: bytes, sample_rate: int = 22050) -> np.ndarray:
    """
    Extract audio features from raw bytes.
    Returns a flat numpy array of shape (1, N_FEATURES).
    Features: MFCC (40), Chroma (12), Mel Spectrogram (128 mean), ZCR (1), RMS (1) = 182 total
    """
    # Load audio from bytes
    audio_buffer = io.BytesIO(audio_bytes)
    y, sr = librosa.load(audio_buffer, sr=sample_rate, mono=True)

    # Trim silence
    y, _ = librosa.effects.trim(y, top_db=20)

    # Ensure minimum length (0.5s)
    min_len = int(sr * 0.5)
    if len(y) < min_len:
        y = np.pad(y, (0, min_len - len(y)))

    features = []

    # 1. MFCC — 40 coefficients (mean + std = 80 values)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=40)
    features.extend(np.mean(mfcc, axis=1))
    features.extend(np.std(mfcc, axis=1))

    # 2. Chroma — 12 pitch classes (mean + std = 24 values)
    chroma = librosa.feature.chroma_stft(y=y, sr=sr)
    features.extend(np.mean(chroma, axis=1))
    features.extend(np.std(chroma, axis=1))

    # 3. Mel Spectrogram — 128 bands (mean only = 128 values)
    mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
    features.extend(np.mean(mel, axis=1))

    # 4. Zero Crossing Rate (mean + std = 2 values)
    zcr = librosa.feature.zero_crossing_rate(y)
    features.append(float(np.mean(zcr)))
    features.append(float(np.std(zcr)))

    # 5. RMS Energy (mean + std = 2 values)
    rms = librosa.feature.rms(y=y)
    features.append(float(np.mean(rms)))
    features.append(float(np.std(rms)))

    # 6. Spectral Centroid (mean + std = 2 values)
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
    features.append(float(np.mean(centroid)))
    features.append(float(np.std(centroid)))

    # 7. Spectral Rolloff (mean + std = 2 values)
    rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
    features.append(float(np.mean(rolloff)))
    features.append(float(np.std(rolloff)))

    feature_array = np.array(features, dtype=np.float32).reshape(1, -1)
    return feature_array


def get_feature_dim() -> int:
    """Return expected feature dimension: 80 + 24 + 128 + 2 + 2 + 2 + 2 = 240"""
    return 240