from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends

from app.database import db
from app.security import get_current_user
from app.services.ai import generate_tip

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/tip")
async def study_tip(lang: str = "en", user: dict = Depends(get_current_user)):
    since = datetime.now(timezone.utc) - timedelta(days=7)
    query = {"user_id": user["id"], "created_at": {"$gte": since}}
    sessions = [s async for s in db.sessions.find(query)]
    return {"tip": await generate_tip(sessions, lang)}