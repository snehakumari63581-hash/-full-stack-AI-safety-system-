"""
Image Moderation Module
Detects: Adult/NSFW, Violence, Minor-sensitive content
Backbone: EfficientNetB0 (TensorFlow/Keras) - matches original project
"""

import os
import numpy as np
from PIL import Image
import io
import logging

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Optional TensorFlow import — falls back to mock inference if not installed
# ---------------------------------------------------------------------------
try:
    import tensorflow as tf
    from tensorflow.keras.applications import EfficientNetB0
    from tensorflow.keras.applications.efficientnet import preprocess_input
    from tensorflow.keras.models import Model
    from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    logger.warning("TensorFlow not installed – using mock classifier for development.")


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
IMG_SIZE = (224, 224)
CLASSES = ["adult", "normal", "violent"]
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/image_model.h5")


# ---------------------------------------------------------------------------
# Model builder
# ---------------------------------------------------------------------------
def build_model(num_classes: int = 3) -> "tf.keras.Model":
    """Build EfficientNetB0-based classifier (same architecture as original project)."""
    base = EfficientNetB0(weights="imagenet", include_top=False, input_shape=(224, 224, 3))
    base.trainable = False

    x = base.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(256, activation="relu")(x)
    x = Dropout(0.3)(x)
    output = Dense(num_classes, activation="softmax")(x)

    return Model(inputs=base.input, outputs=output)


# ---------------------------------------------------------------------------
# Singleton loader
# ---------------------------------------------------------------------------
_model = None

def get_model():
    global _model
    if _model is None and TF_AVAILABLE:
        if os.path.exists(MODEL_PATH):
            logger.info(f"Loading image model from {MODEL_PATH}")
            _model = tf.keras.models.load_model(MODEL_PATH)
        else:
            logger.warning("Pre-trained weights not found – building fresh model (random weights).")
            _model = build_model()
    return _model


# ---------------------------------------------------------------------------
# Core classification function
# ---------------------------------------------------------------------------
def classify_image(image_bytes: bytes) -> dict:
    """
    Classify an image from raw bytes.

    Returns:
        {
            "label": "adult" | "normal" | "violent",
            "confidence": float (0-1),
            "scores": {"adult": float, "normal": float, "violent": float},
            "flagged": bool,
            "risk_level": "low" | "medium" | "high"
        }
    """
    if not TF_AVAILABLE:
        return _mock_classify()

    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize(IMG_SIZE)
        arr = np.array(img, dtype=np.float32)
        arr = preprocess_input(arr)
        arr = np.expand_dims(arr, axis=0)

        model = get_model()
        preds = model.predict(arr, verbose=0)[0]

        label = CLASSES[int(np.argmax(preds))]
        confidence = float(np.max(preds))
        scores = {c: float(preds[i]) for i, c in enumerate(CLASSES)}

        flagged = label in ("adult", "violent") or confidence < 0.6
        risk_level = _risk(label, confidence)

        return {
            "label": label,
            "confidence": round(confidence, 4),
            "scores": {k: round(v, 4) for k, v in scores.items()},
            "flagged": flagged,
            "risk_level": risk_level,
        }

    except Exception as exc:
        logger.error(f"Image classification error: {exc}")
        return {"label": "error", "confidence": 0.0, "scores": {}, "flagged": True, "risk_level": "high"}


def _risk(label: str, confidence: float) -> str:
    if label == "adult" and confidence > 0.8:
        return "high"
    if label == "violent" and confidence > 0.7:
        return "high"
    if label in ("adult", "violent"):
        return "medium"
    return "low"


def _mock_classify() -> dict:
    """Return plausible mock data when TensorFlow is unavailable."""
    import random
    label = random.choice(["normal", "normal", "normal", "adult", "violent"])
    confidence = round(random.uniform(0.60, 0.99), 4)
    remainder = 1.0 - confidence
    other_scores = {c: round(remainder / 2, 4) for c in CLASSES if c != label}
    scores = {label: confidence, **other_scores}
    flagged = label != "normal"
    return {
        "label": label,
        "confidence": confidence,
        "scores": scores,
        "flagged": flagged,
        "risk_level": _risk(label, confidence),
    }
