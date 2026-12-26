import logging
import asyncio
from fastapi import APIRouter, HTTPException
from app.dependencies.database import DB
from sqlalchemy import text

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
async def live():
    return {"status": "ok"}


@router.get("/ready")
async def ready(db: DB):
    try:
        async with asyncio.timeout(3):
            await db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Database health check failed")
        raise HTTPException(status_code=503, detail="database unavailable")

    return {"status": "ok", "database": "ok"}
