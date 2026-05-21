"""
Video Moderation Module
- Extracts frames using OpenCV
- Runs image classifier on each frame
- Detects flagged timestamps
- Aggregates into an overall verdict
"""

import os
import io
import logging
import tempfile
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV not installed – using mock frame extraction.")

from ai_engine.image_moderation.image_classifier import classify_image

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
FRAME_INTERVAL_SEC = 2          # Extract one frame every N seconds
MAX_FRAMES = 60                 # Safety cap


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def moderate_video(video_bytes: bytes, filename: str = "video.mp4") -> Dict[str, Any]:
    """
    Full video moderation pipeline.
    Returns comprehensive moderation report dict.
    """
    if not CV2_AVAILABLE:
        return _mock_video_result()

    # Write bytes to temp file (OpenCV needs a file path)
    suffix = os.path.splitext(filename)[-1] or ".mp4"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(video_bytes)
        tmp_path = tmp.name

    try:
        frames_info = _extract_and_classify_frames(tmp_path)
        verdict = _aggregate_verdict(frames_info)
        return verdict
    finally:
        os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Internals
# ---------------------------------------------------------------------------
def _extract_and_classify_frames(video_path: str) -> List[Dict]:
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    frame_step = max(1, int(fps * FRAME_INTERVAL_SEC))

    results = []
    frame_idx = 0
    extracted = 0

    while cap.isOpened() and extracted < MAX_FRAMES:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_step == 0:
            timestamp_sec = frame_idx / fps
            # Convert BGR frame to JPEG bytes
            _, buf = cv2.imencode(".jpg", frame)
            image_bytes = buf.tobytes()

            classification = classify_image(image_bytes)
            results.append({
                "frame_index": frame_idx,
                "timestamp_sec": round(timestamp_sec, 2),
                "timestamp_label": _fmt_time(timestamp_sec),
                **classification,
            })
            extracted += 1

        frame_idx += 1

    cap.release()
    return results


def _aggregate_verdict(frames: List[Dict]) -> Dict[str, Any]:
    if not frames:
        return {"error": "No frames extracted"}

    flagged_frames = [f for f in frames if f.get("flagged")]
    label_counts: Dict[str, int] = {}
    for f in frames:
        label_counts[f["label"]] = label_counts.get(f["label"], 0) + 1

    dominant_label = max(label_counts, key=label_counts.get)
    avg_confidence = sum(f["confidence"] for f in frames) / len(frames)

    overall_flagged = len(flagged_frames) > 0
    risk_level = "high" if len(flagged_frames) / len(frames) > 0.3 else \
                 "medium" if len(flagged_frames) > 0 else "low"

    return {
        "total_frames_analyzed": len(frames),
        "flagged_frames_count": len(flagged_frames),
        "overall_flagged": overall_flagged,
        "dominant_label": dominant_label,
        "average_confidence": round(avg_confidence, 4),
        "risk_level": risk_level,
        "label_distribution": label_counts,
        "flagged_timestamps": [
            {
                "timestamp_sec": f["timestamp_sec"],
                "timestamp_label": f["timestamp_label"],
                "label": f["label"],
                "confidence": f["confidence"],
            }
            for f in flagged_frames
        ],
        "frame_results": frames,
    }


def _fmt_time(seconds: float) -> str:
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def _mock_video_result() -> Dict:
    import random
    n = 10
    frames = []
    for i in range(n):
        label = random.choice(["normal"] * 7 + ["adult", "violent", "normal"])
        conf = round(random.uniform(0.6, 0.99), 4)
        frames.append({
            "frame_index": i * 48,
            "timestamp_sec": i * 2.0,
            "timestamp_label": _fmt_time(i * 2.0),
            "label": label,
            "confidence": conf,
            "flagged": label != "normal",
            "risk_level": "low" if label == "normal" else "medium",
            "scores": {"adult": 0.1, "normal": 0.7, "violent": 0.2},
        })
    return _aggregate_verdict(frames)
