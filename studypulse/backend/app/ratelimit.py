import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException

from app.security import get_current_user

_hits: dict[str, deque] = defaultdict(deque)


def limit(name: str, max_calls: int, per_seconds: int):
    async def dependency(user: dict = Depends(get_current_user)) -> dict:
        key = f"{name}:{user['id']}"
        now = time.monotonic()
        calls = _hits[key]
        while calls and now - calls[0] > per_seconds:
            calls.popleft()
        if len(calls) >= max_calls:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait a bit and try again.",
            )
        calls.append(now)
        return user

    return dependency