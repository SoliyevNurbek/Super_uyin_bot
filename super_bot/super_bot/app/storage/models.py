from __future__ import annotations

import datetime as dt
from sqlalchemy import String, Integer, BigInteger, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.storage.db import Base
from app.domain.enums import TxType, TxStatus, GameStatus


class User(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("tg_id", name="uq_users_tg_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    referrer_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.utcnow())
    is_banned: Mapped[int] = mapped_column(Integer, default=0)  # 0/1

    referrer = relationship("User", remote_side=[id], lazy="selectin")
    wallet = relationship("Wallet", back_populates="user", uselist=False, lazy="selectin")


class Wallet(Base):
    __tablename__ = "wallets"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), primary_key=True)
    balance: Mapped[int] = mapped_column(BigInteger, default=0)       # store in integer
    bonus_balance: Mapped[int] = mapped_column(BigInteger, default=0) # store in integer

    user = relationship("User", back_populates="wallet", lazy="selectin")


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    tx_type: Mapped[str] = mapped_column(String(20), nullable=False, default=TxType.TOPUP)
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=TxStatus.SUCCESS)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.utcnow())
    meta: Mapped[str] = mapped_column(String(1000), default="{}")

class DiceGame(Base):
    __tablename__ = "dice_games"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    opponent_user_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)

    bet_amount: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    owner_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    opponent_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=GameStatus.CREATED)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=lambda: dt.datetime.utcnow())
    finished_at: Mapped[dt.datetime | None] = mapped_column(DateTime, nullable=True)
