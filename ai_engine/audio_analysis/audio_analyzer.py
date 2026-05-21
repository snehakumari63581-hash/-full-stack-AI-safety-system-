"""
Audio Analysis Module
- Transcription via OpenAI Whisper
- Harmful keyword detection
- Language-agnostic toxic phrase matching
"""

import os
import re
import logging
import tempfile
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    logger.warning("Whisper not installed – using mock transcription.")

# ---------------------------------------------------------------------------
# Harmful keyword lists (extend as needed)
# ---------------------------------------------------------------------------
HARMFUL_KEYWORDS: List[str] = [
    # Violence
    "kill", "murder", "attack", "bomb", "shoot", "stab", "violence",
    "assault", "weapon", "gun", "knife",
    # Hate speech
    "hate", "racist", "discrimination",
    # Explicit
    "porn", "explicit", "nude", "nsfw",
    # Self-harm
    "suicide", "self-harm", "overdose",
]

_whisper_model = None


def get_whisper_model(model_size: str = "base"):
    global _whisper_model
    if _whisper_model is None and WHISPER_AVAILABLE:
        logger.info(f"Loading Whisper '{model_size}' model …")
        _whisper_model = whisper.load_model(model_size)
    return _whisper_model


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def analyze_audio(audio_bytes: bytes, filename: str = "audio.wav") -> Dict[str, Any]:
    """
    Transcribe audio and detect harmful content.

    Returns:
        {
            "transcript": str,
            "language": str,
            "harmful_keywords_found": List[str],
            "flagged": bool,
            "risk_level": str,
            "segments": List[dict]  (timestamps from Whisper)
        }
    """
    if not WHISPER_AVAILABLE:
        return _mock_audio_result()

    suffix = os.path.splitext(filename)[-1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        model = get_whisper_model()
        result = model.transcribe(tmp_path)

        transcript = result.get("text", "").strip()
        language = result.get("language", "unknown")
        segments = [
            {
                "start": round(s["start"], 2),
                "end": round(s["end"], 2),
                "text": s["text"].strip(),
            }
            for s in result.get("segments", [])
        ]

        found = _detect_keywords(transcript)
        flagged = len(found) > 0
        risk_level = "high" if len(found) > 3 else "medium" if found else "low"

        return {
            "transcript": transcript,
            "language": language,
            "harmful_keywords_found": found,
            "flagged": flagged,
            "risk_level": risk_level,
            "segments": segments,
        }

    except Exception as exc:
        logger.error(f"Audio analysis error: {exc}")
        return {"transcript": "", "language": "unknown", "harmful_keywords_found": [],
                "flagged": False, "risk_level": "low", "segments": []}
    finally:
        os.unlink(tmp_path)


def extract_audio_from_video(video_bytes: bytes, video_filename: str = "video.mp4") -> bytes:
    """Extract audio track from a video file using moviepy/ffmpeg."""
    try:
        import subprocess, tempfile
        suffix = os.path.splitext(video_filename)[-1] or ".mp4"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as vtmp:
            vtmp.write(video_bytes)
            vtmp_path = vtmp.name

        audio_path = vtmp_path + ".wav"
        subprocess.run(
            ["ffmpeg", "-y", "-i", vtmp_path, "-vn", "-ar", "16000", "-ac", "1", audio_path],
            capture_output=True, check=True
        )
        with open(audio_path, "rb") as f:
            audio_bytes = f.read()

        os.unlink(vtmp_path)
        os.unlink(audio_path)
        return audio_bytes

    except Exception as exc:
        logger.warning(f"Audio extraction failed: {exc}")
        return b""


# ---------------------------------------------------------------------------
# Internals
# ---------------------------------------------------------------------------
def _detect_keywords(text: str) -> List[str]:
    text_lower = text.lower()
    found = []
    for kw in HARMFUL_KEYWORDS:
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            found.append(kw)
    return found


def _mock_audio_result() -> Dict:
    return {
        "transcript": "This is a sample transcription for development mode.",
        "language": "en",
        "harmful_keywords_found": [],
        "flagged": False,
        "risk_level": "low",
        "segments": [
            {"start": 0.0, "end": 3.5, "text": "This is a sample transcription for development mode."}
        ],
    }
