from __future__ import annotations
from aiogram import Router
from aiogram.types import Message

router = Router()

@router.message(lambda m: (m.text or "").strip() == "/ref")
async def ref(message: Message):
    await message.answer(
        f"👥 Referal havolangiz:\n"
        f"https://t.me/{(await message.bot.get_me()).username}?start={message.from_user.id}"
    )
