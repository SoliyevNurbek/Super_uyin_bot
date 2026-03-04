from __future__ import annotations

import asyncio
import os
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from app.config import load_config
from app.logging_conf import setup_logging
from app.bot.dispatcher import build_dispatcher
from app.storage.db import init_db
from aiogram import Bot
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties


async def main() -> None:
    cfg = load_config()
    setup_logging(cfg.log_level)

    # ensure data dir exists for sqlite
    os.makedirs("./data", exist_ok=True)

    await init_db(cfg.database_url)

    bot = Bot(
    token=cfg.bot_token,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
    dp: Dispatcher = build_dispatcher(cfg)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
