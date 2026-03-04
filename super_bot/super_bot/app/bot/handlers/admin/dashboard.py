from __future__ import annotations
from aiogram import Router
from aiogram.types import Message
from sqlalchemy import select, func

from app.storage.models import User, Transaction
from app.services.user_service import UserService

router = Router()

def _is_admin(data) -> bool:
    return bool(data.get("is_admin"))

@router.message(lambda m: (m.text or "").startswith("/admin"))
async def admin_panel(message: Message, db, is_admin: bool):
    if not is_admin:
        return

    users_count = (await db.execute(select(func.count()).select_from(User))).scalar_one()
    tx_count = (await db.execute(select(func.count()).select_from(Transaction))).scalar_one()

    await message.answer(
        "🛠 <b>Admin panel</b>\n"
        f"👤 Users: <b>{users_count}</b>\n"
        f"🧾 Transactions: <b>{tx_count}</b>\n\n"
        "Buyruqlar:\n"
        "• /ban <tg_id>\n"
        "• /unban <tg_id>"
    )

@router.message(lambda m: (m.text or "").startswith("/ban"))
async def ban_user(message: Message, db, is_admin: bool):
    if not is_admin:
        return
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Misol: /ban 123456789")
        return
    tg_id = int(parts[1])
    us = UserService(db)
    await us.ban_by_tg_id(tg_id, True)
    await message.answer("✅ Ban qo'yildi.")

@router.message(lambda m: (m.text or "").startswith("/unban"))
async def unban_user(message: Message, db, is_admin: bool):
    if not is_admin:
        return
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Misol: /unban 123456789")
        return
    tg_id = int(parts[1])
    us = UserService(db)
    await us.ban_by_tg_id(tg_id, False)
    await message.answer("✅ Ban olindi.")
