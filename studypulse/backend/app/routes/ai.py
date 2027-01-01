from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends

from app.database import db
from app.ratelimit import limit
from app.services.ai import generate_tip

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/tip")
async def study_tip(lang: str = "en", user: dict = Depends(limit("tip", 10, 3600, global_max=300))):
    since = datetime.now(timezone.utc) - timedelta(days=7)
    query = {"user_id": user["id"], "created_at": {"$gte": since}}
    sessions = [s async for s in db.sessions.find(query)]
    return {"tip": await generate_tip(sessions, lang)}