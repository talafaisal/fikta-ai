from fastapi import APIRouter
from datetime import datetime
from backend.config.settings import settings

router = APIRouter()

@router.get("/")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version
    }

@router.get("/ready")
async def readiness_check():
    return {"status": "ready", "app": settings.app_name}