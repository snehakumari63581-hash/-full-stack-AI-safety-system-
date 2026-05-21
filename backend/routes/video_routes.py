"""Video moderation routes — video + audio pipeline."""
import os
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from ai_engine.video_moderation.video_moderator import moderate_video
from ai_engine.audio_analysis.audio_analyzer import analyze_audio, extract_audio_from_video
from ai_engine.shared.report_generator import build_video_report
from backend.middleware.auth import get_current_user
from backend.config.settings import settings

router = APIRouter()

ALLOWED_VIDEO_TYPES = {"video/mp4", "video/mpeg", "video/quicktime", "video/x-msvideo", "video/webm"}


@router.post("/video", summary="Moderate a video (frames + audio)")
async def moderate_video_endpoint(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    if file.content_type not in ALLOWED_VIDEO_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")

    video_bytes = await file.read()
    max_bytes = settings.MAX_VIDEO_SIZE_MB * 1024 * 1024
    if len(video_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail=f"Video exceeds {settings.MAX_VIDEO_SIZE_MB} MB limit")

    # Save upload
    upload_path = os.path.join(settings.UPLOAD_DIR, "videos", file.filename)
    os.makedirs(os.path.dirname(upload_path), exist_ok=True)
    with open(upload_path, "wb") as f:
        f.write(video_bytes)

    # Video frame moderation
    video_result = moderate_video(video_bytes, file.filename)

    # Audio extraction + analysis
    audio_bytes = extract_audio_from_video(video_bytes, file.filename)
    audio_result = analyze_audio(audio_bytes, file.filename + ".wav") if audio_bytes else {
        "transcript": "", "language": "unknown", "harmful_keywords_found": [],
        "flagged": False, "risk_level": "low", "segments": []
    }

    # Build report
    report = build_video_report(file.filename, video_result, audio_result)

    return {
        "success": True,
        "filename": file.filename,
        "video_moderation": video_result,
        "audio_analysis": audio_result,
        "report_id": report["report_id"],
        "combined_flagged": report["combined_flagged"],
        "combined_risk_level": report["combined_risk_level"],
        "summary": report["summary"],
    }
