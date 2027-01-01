import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException

from app.security import get_current_user

_hits: dict[str, deque] = defaultdict(deque)


def _allow(key: str, max_calls: int, per_seconds: int) -> bool:
    now = time.monotonic()
    calls = _hits[key]
    while calls and now - calls[0] > per_seconds:
        calls.popleft()
    if len(calls) >= max_calls:
        return False
    calls.append(now)
    return True


def limit(name: str, max_calls: int, per_seconds: int, global_max: int | None = None):
    async def dependency(user: dict = Depends(get_current_user)) -> dict:
        if not _allow(f"{name}:{user['id']}", max_calls, per_seconds):
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait a bit and try again.",
            )
        if global_max is not None and not _allow(f"{name}:all", global_max, per_seconds):
            raise HTTPException(
                status_code=429,
                detail="The AI is very busy right now. Please try again later.",
            )
        return user

    return dependency