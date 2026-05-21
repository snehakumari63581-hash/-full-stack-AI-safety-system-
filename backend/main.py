"""
AI-Powered Multi-Modal Content Moderation Platform — FastAPI Backend
"""

import os
import sys
import logging

# Ensure ai_engine is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.routes import image_routes, video_routes, report_routes, auth_routes
from backend.config.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app = FastAPI(
    title="AI Content Safety Platform",
    description="Multi-modal content moderation: images, videos, audio",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# ---------------------------------------------------------------------------
# CORS
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(auth_routes.router,   prefix="/api/auth",    tags=["Auth"])
app.include_router(image_routes.router,  prefix="/api/moderate", tags=["Image Moderation"])
app.include_router(video_routes.router,  prefix="/api/moderate", tags=["Video Moderation"])
app.include_router(report_routes.router, prefix="/api/reports",  tags=["Reports"])


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
