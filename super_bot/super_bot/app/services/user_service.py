from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.repos.user_repo import UserRepo


class UserService:
    def __init__(self, db: AsyncSession):
        self.users = UserRepo(db)
        self.db = db

    async def ensure_user(self, tg_id: int, ref_tg_id: int | None) -> int:
        user = await self.users.get_by_tg_id(tg_id)
        if user:
            return user.id

        referrer_id = None
        if ref_tg_id and ref_tg_id != tg_id:
            ref_user = await self.users.get_by_tg_id(ref_tg_id)
            if ref_user:
                referrer_id = ref_user.id

        user = await self.users.create_user(tg_id=tg_id, referrer_id=referrer_id)
        await self.db.commit()
        return user.id

    async def ban_by_tg_id(self, tg_id: int, ban: bool) -> None:
        await self.users.set_ban(tg_id=tg_id, is_banned=ban)
        await self.db.commit()
