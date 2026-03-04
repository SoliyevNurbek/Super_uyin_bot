from __future__ import annotations
from aiogram import Router, F
from aiogram.types import Message

from app.services.user_service import UserService

router = Router()

@router.message(F.text.regexp(r"^/start(\s+\d+)?$"))
async def start(message: Message, db):
    # referral: /start <ref_tg_id>
    ref_tg_id = None
    parts = (message.text or "").split()
    if len(parts) >= 2 and parts[1].isdigit():
        ref_tg_id = int(parts[1])

    us = UserService(db)
    await us.ensure_user(tg_id=message.from_user.id, ref_tg_id=ref_tg_id)

    await message.answer(
        "👋 Assalomu alaykum!\n"
        "Bu <b>Super Bot</b> starter.\n\n"
        "Buyruqlar:\n"
        "• /balance — balans\n"
        "• /dice_create 1000 — dice o'yin yaratish\n"
        "• /dice_join <game_id> — o'yinga qo'shilish\n"
        "• /admin — admin panel (faqat admin)\n"
    )
