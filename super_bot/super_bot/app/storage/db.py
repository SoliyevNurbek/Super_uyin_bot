from __future__ import annotations

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

engine = None
async_session_maker: async_sessionmaker[AsyncSession] | None = None

class Base(DeclarativeBase):
    pass

async def init_db(database_url: str) -> None:
    global engine, async_session_maker
    engine = create_async_engine(database_url, echo=False, future=True)
    async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

    from app.storage.models import User, Wallet, Transaction, DiceGame  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
