from __future__ import annotations
import json
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.models import Transaction
from app.domain.enums import TxType, TxStatus


class TxRepo:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add(self, user_id: int, tx_type: TxType, amount: int, status: TxStatus = TxStatus.SUCCESS, meta: dict | None = None) -> None:
        t = Transaction(
            user_id=user_id,
            tx_type=str(tx_type),
            amount=int(amount),
            status=str(status),
            meta=json.dumps(meta or {}, ensure_ascii=False),
        )
        self.db.add(t)
