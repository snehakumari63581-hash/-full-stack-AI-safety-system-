"""Report CRUD routes."""
from fastapi import APIRouter, Depends, HTTPException

from ai_engine.shared.report_generator import list_reports, get_report
from backend.middleware.auth import get_current_user

router = APIRouter()


@router.get("/", summary="List recent moderation reports")
def get_reports(limit: int = 20, current_user: dict = Depends(get_current_user)):
    return {"reports": list_reports(limit=limit)}


@router.get("/{report_id}", summary="Get a specific report by ID")
def get_single_report(report_id: str, current_user: dict = Depends(get_current_user)):
    report = get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
