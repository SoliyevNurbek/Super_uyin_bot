from __future__ import annotations
from aiogram import Router
from aiogram.types import Message

from app.services.wallet_service import WalletService

router = Router()

@router.message(lambda m: (m.text or "").startswith("/balance"))
async def balance(message: Message, db):
    ws = WalletService(db)
    w = await ws.get_wallet_by_tg_id(message.from_user.id)
    await message.answer(f"💰 Balans: <b>{w.balance}</b>\n🎁 Bonus: <b>{w.bonus_balance}</b>")
