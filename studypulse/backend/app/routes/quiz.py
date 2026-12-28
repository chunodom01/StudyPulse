from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.database import db
from app.security import get_current_user
from app.services.quiz import generate_quiz
from app.ratelimit import limit
router = APIRouter(prefix="/quiz", tags=["quiz"])

SUBJECTS = {
    "Mathematics",
    "Physics",
    "Chemistry",
    "Biology",
    "Earth Science",
    "Khmer Language",
    "History",
    "Geography",
    "Moral & Civics",
    "English",
    "ICT",
}


class QuizResultIn(BaseModel):
    grade: int = Field(ge=7, le=12)
    subject: str
    score: int = Field(ge=0)
    total: int = Field(ge=1, le=10)


@router.get("/")
async def get_quiz(
    grade: Annotated[int, Query(ge=7, le=12)],
    subject: str,
    count: Annotated[int, Query(ge=1, le=10)] = 5,
    lang: str = "en",
    topic: Annotated[str, Query(max_length=100)] = "",
   user: dict = Depends(limit("quiz", 10, 3600)),
):
    if subject not in SUBJECTS:
        raise HTTPException(status_code=400, detail="Unknown subject")
    if lang not in ("en", "km"):
        lang = "en"

    questions = await generate_quiz(grade, subject, count, lang, topic.strip())
    if not questions:
        raise HTTPException(
            status_code=503, detail="The AI is busy right now. Please try again."
        )
    return {"grade": grade, "subject": subject, "questions": questions}


@router.post("/results")
async def save_result(data: QuizResultIn, user: dict = Depends(get_current_user)):
    if data.subject not in SUBJECTS:
        raise HTTPException(status_code=400, detail="Unknown subject")
    if data.score > data.total:
        raise HTTPException(status_code=400, detail="Score cannot be higher than total")

    doc = data.model_dump()
    doc["user_id"] = user["id"]
    doc["created_at"] = datetime.now(timezone.utc)
    result = await db.quiz_results.insert_one(doc)
    return {"id": str(result.inserted_id)}


@router.get("/stats")
async def quiz_stats(user: dict = Depends(get_current_user)):
    results = [
        r
        async for r in db.quiz_results.find({"user_id": user["id"]}).sort("created_at", -1)
    ]

    by_subject = {}
    for r in results:
        s = by_subject.setdefault(r["subject"], {"attempts": 0, "score": 0, "total": 0})
        s["attempts"] += 1
        s["score"] += r["score"]
        s["total"] += r["total"]

    subjects = [
        {
            "subject": name,
            "attempts": v["attempts"],
            "percent": round(100 * v["score"] / v["total"]),
        }
        for name, v in by_subject.items()
    ]
    subjects.sort(key=lambda x: x["percent"])  # weakest first

    all_score = sum(r["score"] for r in results)
    all_total = sum(r["total"] for r in results)

    recent = [
        {
            "id": str(r["_id"]),
            "grade": r["grade"],
            "subject": r["subject"],
            "score": r["score"],
            "total": r["total"],
            "created_at": r["created_at"].isoformat() + "Z",
        }
        for r in results[:5]
    ]

    return {
        "quizzes": len(results),
        "average_percent": round(100 * all_score / all_total) if all_total else 0,
        "subjects": subjects,
        "recent": recent,
    }