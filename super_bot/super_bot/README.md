# Super Telegram Bot (Aiogram 3 + SQLAlchemy Async)

This is a production-ready **starter** for a Telegram bot with:
- Users + referral tracking
- Wallet (balance + bonus) with transaction log
- Dice game (bet, match, settle)
- Admin basics (ban/unban, stats)
- Async SQLAlchemy with SQLite by default (easy to run)
- Optional Redis-ready hooks (rate-limit/FSM) – not required to run

## 1) Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

Create `.env` (copy from `.env.example`) and put your bot token.

## 2) Run
```bash
python -m app.main
```

## 3) DB
SQLite file will be created at `data/bot.db` automatically.
Tables are created on startup.

## Notes
- For real money systems: keep amounts in **integer smallest unit** (e.g., so'm) and log every change in `transactions`.
- Replace SQLite with Postgres later by changing `DATABASE_URL` in `.env`.

