"""
Health check and system telemetry endpoint.
"""

from fastapi import APIRouter
from datetime import datetime, timezone
import torch
from backend.app.core.config import settings

router = APIRouter()


@router.get("/health", tags=["system"])
def health_check():
    """Returns application status, system timestamp, and device information."""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "device": "cuda" if torch.cuda.is_available() else "cpu",
    }
