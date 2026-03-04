from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.storage.models import User
from app.storage.repos.game_repo import GameRepo
from app.services.wallet_service import WalletService
from app.domain.enums import GameStatus
from app.domain.errors import NotAllowed


class GameService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.games = GameRepo(db)
        self.wallet = WalletService(db)

    async def _user_id(self, tg_id: int) -> int:
        res = await self.db.execute(select(User).where(User.tg_id == tg_id))
        return res.scalar_one().id

    async def create_dice_game(self, owner_tg_id: int, bet_amount: int) -> int:
        owner_user_id = await self._user_id(owner_tg_id)
        await self.wallet.bet(owner_user_id, bet_amount)  # reserve by subtracting now
        g = await self.games.create_game(owner_user_id, bet_amount)
        await self.db.commit()
        return g.id

    async def join_game(self, game_id: int, opponent_tg_id: int) -> None:
        g = await self.games.get_open_game(game_id)
        if not g:
            raise NotAllowed("Game not found")
        if g.status != str(GameStatus.CREATED):
            raise NotAllowed("Game already started")
        opponent_user_id = await self._user_id(opponent_tg_id)
        if opponent_user_id == g.owner_user_id:
            raise NotAllowed("You cannot join your own game")

        await self.wallet.bet(opponent_user_id, g.bet_amount)
        await self.games.match(game_id, opponent_user_id)
        await self.db.commit()

    async def settle(self, game_id: int, owner_score: int, opponent_score: int) -> int | None:
        g = await self.games.get_open_game(game_id)
        if not g or g.status != str(GameStatus.MATCHED):
            return None

        pot = g.bet_amount * 2
        if owner_score > opponent_score:
            await self.wallet.win(g.owner_user_id, pot)
            winner = g.owner_user_id
            status = GameStatus.FINISHED
        elif opponent_score > owner_score:
            await self.wallet.win(g.opponent_user_id, pot)  # type: ignore[arg-type]
            winner = g.opponent_user_id
            status = GameStatus.FINISHED
        else:
            # draw: refund both
            await self.wallet.win(g.owner_user_id, g.bet_amount)
            await self.wallet.win(g.opponent_user_id, g.bet_amount)  # type: ignore[arg-type]
            winner = None
            status = GameStatus.FINISHED

        await self.games.set_scores_finish(game_id, owner_score, opponent_score, status)
        await self.db.commit()
        return winner
