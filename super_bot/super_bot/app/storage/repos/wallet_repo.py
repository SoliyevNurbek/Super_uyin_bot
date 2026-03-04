from __future__ import annotations
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.models import Wallet


class WalletRepo:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_user_id(self, user_id: int) -> Wallet:
        res = await self.db.execute(select(Wallet).where(Wallet.user_id == user_id))
        w = res.scalar_one()
        return w

    async def add_balance(self, user_id: int, delta: int) -> None:
        # atomic update
        await self.db.execute(
            update(Wallet)
            .where(Wallet.user_id == user_id)
            .values(balance=Wallet.balance + delta)
        )

    async def add_bonus(self, user_id: int, delta: int) -> None:
        await self.db.execute(
            update(Wallet)
            .where(Wallet.user_id == user_id)
            .values(bonus_balance=Wallet.bonus_balance + delta)
        )
