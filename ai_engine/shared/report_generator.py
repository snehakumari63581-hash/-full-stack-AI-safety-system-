"""
Shared Utilities — Report Generator
Saves JSON moderation reports to disk and returns structured dicts.
"""

import os
import json
import uuid
import logging
from datetime import datetime, timezone
from typing import Any, Dict

logger = logging.getLogger(__name__)

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "../../reports")
os.makedirs(REPORTS_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Report builder
# ---------------------------------------------------------------------------
def build_image_report(filename: str, classification: Dict) -> Dict[str, Any]:
    report = {
        "report_id": str(uuid.uuid4()),
        "type": "image",
        "filename": filename,
        "timestamp": _now(),
        "result": classification,
        "summary": _image_summary(classification),
    }
    _save(report)
    return report


def build_video_report(filename: str, video_result: Dict, audio_result: Dict) -> Dict[str, Any]:
    combined_flagged = video_result.get("overall_flagged") or audio_result.get("flagged")
    risk_scores = [video_result.get("risk_level", "low"), audio_result.get("risk_level", "low")]
    combined_risk = "high" if "high" in risk_scores else "medium" if "medium" in risk_scores else "low"

    report = {
        "report_id": str(uuid.uuid4()),
        "type": "video",
        "filename": filename,
        "timestamp": _now(),
        "video_moderation": video_result,
        "audio_analysis": audio_result,
        "combined_flagged": combined_flagged,
        "combined_risk_level": combined_risk,
        "summary": _video_summary(video_result, audio_result),
    }
    _save(report)
    return report


# ---------------------------------------------------------------------------
# Internals
# ---------------------------------------------------------------------------
def _image_summary(c: Dict) -> str:
    label = c.get("label", "unknown")
    conf = round(c.get("confidence", 0) * 100, 1)
    risk = c.get("risk_level", "unknown")
    flag = "⚠️ FLAGGED" if c.get("flagged") else "✅ SAFE"
    return f"{flag} | Label: {label} ({conf}%) | Risk: {risk}"


def _video_summary(v: Dict, a: Dict) -> str:
    total = v.get("total_frames_analyzed", 0)
    flagged_f = v.get("flagged_frames_count", 0)
    audio_flag = "audio flagged" if a.get("flagged") else "audio clear"
    risk = v.get("risk_level", "low")
    flag = "⚠️ FLAGGED" if (v.get("overall_flagged") or a.get("flagged")) else "✅ SAFE"
    return f"{flag} | {flagged_f}/{total} frames flagged | {audio_flag} | Risk: {risk}"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _save(report: Dict):
    path = os.path.join(REPORTS_DIR, f"{report['report_id']}.json")
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    logger.info(f"Report saved: {path}")


def list_reports(limit: int = 50) -> list:
    files = sorted(
        [f for f in os.listdir(REPORTS_DIR) if f.endswith(".json")],
        reverse=True
    )[:limit]
    reports = []
    for fname in files:
        try:
            with open(os.path.join(REPORTS_DIR, fname)) as f:
                reports.append(json.load(f))
        except Exception:
            pass
    return reports


def get_report(report_id: str) -> Dict | None:
    path = os.path.join(REPORTS_DIR, f"{report_id}.json")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)
