"""
Model Download Helper
Run this script to download / verify AI model weights.

Usage:
    python scripts/download_models.py
"""

import os
import sys

MODELS_DIR = os.path.join(os.path.dirname(__file__), "../ai_engine/models")
os.makedirs(MODELS_DIR, exist_ok=True)


def check_image_model():
    path = os.path.join(MODELS_DIR, "image_model.h5")
    if os.path.exists(path):
        size_mb = os.path.getsize(path) / (1024 * 1024)
        print(f"✅ image_model.h5 found ({size_mb:.1f} MB)")
    else:
        print("⚠️  image_model.h5 NOT found.")
        print("   Place your trained EfficientNetB0 weights at:")
        print(f"   {path}")
        print()
        print("   To train from scratch, run the notebook in the original")
        print("   nsfw-content-classifier project (efficient_net/efficient_net.ipynb)")
        print()
        print("   The platform runs in MOCK MODE until weights are provided.")


def check_whisper():
    try:
        import whisper
        print("✅ OpenAI Whisper installed")
        # Trigger model download
        print("   Downloading 'base' Whisper model (~74 MB)…")
        whisper.load_model("base")
        print("✅ Whisper base model ready")
    except ImportError:
        print("⚠️  Whisper not installed. Run: pip install openai-whisper")


if __name__ == "__main__":
    print("=" * 50)
    print("AI Content Safety Platform — Model Check")
    print("=" * 50)
    check_image_model()
    print()
    check_whisper()
    print()
    print("Done. Start the backend with: uvicorn backend.main:app --reload")
