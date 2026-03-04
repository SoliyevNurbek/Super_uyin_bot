from __future__ import annotations

from aiogram import Router
from aiogram.types import Message

from app.services.game_service import GameService
from app.domain.errors import NotEnoughBalance, NotAllowed

router = Router()

# In-memory map of pending dice messages: game_id -> {owner_msg_id, opponent_msg_id}
_pending: dict[int, dict[str, int]] = {}

@router.message(lambda m: (m.text or "").startswith("/dice_create"))
async def dice_create(message: Message, db):
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Misol: /dice_create 1000")
        return

    bet = int(parts[1])
    if bet <= 0:
        await message.answer("Stavka 0 dan katta bo'lishi kerak.")
        return

    gs = GameService(db)
    try:
        game_id = await gs.create_dice_game(owner_tg_id=message.from_user.id, bet_amount=bet)
    except NotEnoughBalance:
        await message.answer("❌ Balans yetarli emas.")
        return

    await message.answer(
        f"🎲 O'yin yaratildi!\n"
        f"Game ID: <b>{game_id}</b>\n"
        f"Stavka: <b>{bet}</b>\n\n"
        f"Qo'shilish: /dice_join {game_id}"
    )

@router.message(lambda m: (m.text or "").startswith("/dice_join"))
async def dice_join(message: Message, db):
    parts = (message.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("Misol: /dice_join 12")
        return

    game_id = int(parts[1])
    gs = GameService(db)
    try:
        await gs.join_game(game_id=game_id, opponent_tg_id=message.from_user.id)
    except NotEnoughBalance:
        await message.answer("❌ Balans yetarli emas.")
        return
    except NotAllowed as e:
        await message.answer(f"❌ {e}")
        return

    await message.answer("✅ O'yinga qo'shildingiz! Endi har ikki tomon /dice yuborsin.")

@router.message(lambda m: m.dice is not None)
async def on_dice(message: Message, db):
    # Find latest matched game where this user participates and not settled:
    # For simplicity: user provides /dice_join then both send dice right away.
    # We'll settle the most recent matched game that doesn't have this player's score.
    from sqlalchemy import select
    from app.storage.models import User, DiceGame
    from app.domain.enums import GameStatus

    # get internal user
    res = await db.execute(select(User).where(User.tg_id == message.from_user.id))
    user = res.scalar_one_or_none()
    if not user:
        return

    # find a matched game where user is owner/opponent and score missing
    q = (
        select(DiceGame)
        .where(DiceGame.status == str(GameStatus.MATCHED))
        .where((DiceGame.owner_user_id == user.id) | (DiceGame.opponent_user_id == user.id))
        .order_by(DiceGame.id.desc())
        .limit(1)
    )
    resg = await db.execute(q)
    g = resg.scalar_one_or_none()
    if not g:
        return

    score = int(message.dice.value)

    # store score in-memory until both present; then settle via service
    state = _pending.setdefault(g.id, {})
    if user.id == g.owner_user_id:
        state["owner_score"] = score
    else:
        state["opponent_score"] = score

    if "owner_score" in state and "opponent_score" in state:
        gs = GameService(db)
        winner_user_id = await gs.settle(g.id, state["owner_score"], state["opponent_score"])
        del _pending[g.id]

        if winner_user_id is None:
            await message.answer(
                f"🤝 Durang!\n"
                f"Natijalar: owner={state['owner_score']}, opponent={state['opponent_score']}\n"
                f"Pul qaytarildi."
            )
        else:
            await message.answer(
                f"🏆 O'yin tugadi!\n"
                f"Natijalar: owner={state['owner_score']}, opponent={state['opponent_score']}\n"
                f"G'olib user_id (ichki): <b>{winner_user_id}</b>"
            )
    else:
        await message.answer("✅ Dice qabul qilindi. Qarshi tomon ham dice yuborsin.")
