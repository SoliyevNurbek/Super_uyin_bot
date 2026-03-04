from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.storage.models import User, Wallet
from app.storage.repos.wallet_repo import WalletRepo
from app.storage.repos.tx_repo import TxRepo
from app.domain.enums import TxType
from app.domain.errors import NotEnoughBalance


class WalletService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.wallets = WalletRepo(db)
        self.txs = TxRepo(db)

    async def get_wallet_by_tg_id(self, tg_id: int) -> Wallet:
        res = await self.db.execute(select(User).where(User.tg_id == tg_id))
        user = res.scalar_one()
        return await self.wallets.get_by_user_id(user.id)

    async def topup(self, user_id: int, amount: int) -> None:
        await self.wallets.add_balance(user_id, amount)
        await self.txs.add(user_id=user_id, tx_type=TxType.TOPUP, amount=amount, meta={"note": "manual_topup"})
        await self.db.commit()

    async def bet(self, user_id: int, amount: int) -> None:
        w = await self.wallets.get_by_user_id(user_id)
        if w.balance < amount:
            raise NotEnoughBalance()
        await self.wallets.add_balance(user_id, -amount)
        await self.txs.add(user_id=user_id, tx_type=TxType.BET, amount=-amount, meta={"note": "dice_bet"})
        await self.db.commit()

    async def win(self, user_id: int, amount: int) -> None:
        await self.wallets.add_balance(user_id, amount)
        await self.txs.add(user_id=user_id, tx_type=TxType.WIN, amount=amount, meta={"note": "dice_win"})
        await self.db.commit()
