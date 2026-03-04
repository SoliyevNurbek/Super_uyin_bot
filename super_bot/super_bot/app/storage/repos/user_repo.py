from __future__ import annotations
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.models import User, Wallet


class UserRepo:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_tg_id(self, tg_id: int) -> User | None:
        res = await self.db.execute(select(User).where(User.tg_id == tg_id))
        return res.scalar_one_or_none()

    async def create_user(self, tg_id: int, referrer_id: int | None) -> User:
        user = User(tg_id=tg_id, referrer_id=referrer_id)
        self.db.add(user)
        await self.db.flush()  # get user.id

        wallet = Wallet(user_id=user.id, balance=0, bonus_balance=0)
        self.db.add(wallet)
        await self.db.flush()
        return user

    async def set_ban(self, tg_id: int, is_banned: bool) -> None:
        await self.db.execute(
            update(User).where(User.tg_id == tg_id).values(is_banned=1 if is_banned else 0)
        )
