from __future__ import annotations
import datetime as dt
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.models import DiceGame
from app.domain.enums import GameStatus


class GameRepo:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_game(self, owner_user_id: int, bet_amount: int) -> DiceGame:
        g = DiceGame(owner_user_id=owner_user_id, bet_amount=bet_amount, status=str(GameStatus.CREATED))
        self.db.add(g)
        await self.db.flush()
        return g

    async def get_open_game(self, game_id: int) -> DiceGame | None:
        res = await self.db.execute(select(DiceGame).where(DiceGame.id == game_id))
        return res.scalar_one_or_none()

    async def match(self, game_id: int, opponent_user_id: int) -> None:
        await self.db.execute(
            update(DiceGame)
            .where(DiceGame.id == game_id)
            .values(opponent_user_id=opponent_user_id, status=str(GameStatus.MATCHED))
        )

    async def set_scores_finish(self, game_id: int, owner_score: int, opponent_score: int, status: GameStatus) -> None:
        await self.db.execute(
            update(DiceGame)
            .where(DiceGame.id == game_id)
            .values(
                owner_score=owner_score,
                opponent_score=opponent_score,
                status=str(status),
                finished_at=dt.datetime.utcnow(),
            )
        )
