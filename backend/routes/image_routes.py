"""Image moderation routes."""
import os
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from ai_engine.image_moderation.image_classifier import classify_image
from ai_engine.shared.report_generator import build_image_report
from backend.middleware.auth import get_current_user
from backend.config.settings import settings

router = APIRouter()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


@router.post("/image", summary="Moderate a single image")
async def moderate_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    # Validate type
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.content_type}")

    # Read & size-check
    image_bytes = await file.read()
    max_bytes = settings.MAX_IMAGE_SIZE_MB * 1024 * 1024
    if len(image_bytes) > max_bytes:
        raise HTTPException(status_code=413, detail=f"Image exceeds {settings.MAX_IMAGE_SIZE_MB} MB limit")

    # Save to uploads
    upload_path = os.path.join(settings.UPLOAD_DIR, "images", file.filename)
    os.makedirs(os.path.dirname(upload_path), exist_ok=True)
    with open(upload_path, "wb") as f:
        f.write(image_bytes)

    # Run classification
    classification = classify_image(image_bytes)

    # Build & save report
    report = build_image_report(file.filename, classification)

    return {
        "success": True,
        "filename": file.filename,
        "classification": classification,
        "report_id": report["report_id"],
        "summary": report["summary"],
    }
