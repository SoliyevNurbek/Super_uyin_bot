from __future__ import annotations

from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import Config
from app.bot.middlewares.auth import AdminMiddleware
from app.bot.middlewares.db_session import DbSessionMiddleware
from app.bot.middlewares.throttling import ThrottlingMiddleware

from app.bot.handlers.start import router as start_router
from app.bot.handlers.referral import router as referral_router
from app.bot.handlers.wallet import router as wallet_router
from app.bot.handlers.dice_game import router as dice_router
from app.bot.handlers.admin.dashboard import router as admin_router


def build_dispatcher(cfg: Config) -> Dispatcher:
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # middlewares
    dp.update.middleware(ThrottlingMiddleware(limit_per_sec=3))
    dp.update.middleware(DbSessionMiddleware())
    dp.update.middleware(AdminMiddleware(admin_ids=cfg.admin_ids))

    # routers
    dp.include_router(start_router)
    dp.include_router(referral_router)
    dp.include_router(wallet_router)
    dp.include_router(dice_router)
    dp.include_router(admin_router)

    return dp
