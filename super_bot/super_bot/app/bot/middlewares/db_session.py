from __future__ import annotations
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from typing import Callable, Awaitable, Any


class DbSessionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # import here - after init_db() is called
        from app.storage.db import async_session_maker
        async with async_session_maker() as session:
            data["db"] = session
            return await handler(event, data)