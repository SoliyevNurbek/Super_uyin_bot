from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

def _csv_ints(value: str) -> set[int]:
    out: set[int] = set()
    for part in (value or "").split(","):
        part = part.strip()
        if part.isdigit():
            out.add(int(part))
    return out

@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: set[int]
    database_url: str
    log_level: str = "INFO"

def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is missing. Create .env from .env.example and set BOT_TOKEN.")
    admin_ids = _csv_ints(os.getenv("ADMIN_IDS", ""))
    db_url = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/bot.db").strip()
    log_level = os.getenv("LOG_LEVEL", "INFO").strip().upper()
    return Config(
        bot_token=token,
        admin_ids=admin_ids,
        database_url=db_url,
        log_level=log_level,
    )
