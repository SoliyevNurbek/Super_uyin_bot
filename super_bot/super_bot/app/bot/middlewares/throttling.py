from __future__ import annotations
import time
from collections import defaultdict
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Awaitable, Any


class ThrottlingMiddleware(BaseMiddleware):
    """Simple anti-spam rate limit per user (in-memory).
    For production, use Redis.
    """

    def __init__(self, limit_per_sec: float = 3.0):
        self.limit_per_sec = max(limit_per_sec, 0.1)
        self._last: dict[int, float] = defaultdict(lambda: 0.0)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")
        if user:
            now = time.time()
            last = self._last[user.id]
            min_interval = 1.0 / self.limit_per_sec
            if (now - last) < min_interval:
                # silently drop
                return
            self._last[user.id] = now
        return await handler(event, data)
