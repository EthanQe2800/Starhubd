from aiogram import Router, F
from aiogram.types import CallbackQuery

from database import get_leaderboard, get_user
from keyboards.inline import leaderboard_kb, back_kb

router = Router()


@router.callback_query(F.data == "leaderboard")
async def show_leaderboard(call: CallbackQuery):
    await call.message.edit_text(
        "🏆 <b>Leaderboard</b>\n\nChoose a category:",
        reply_markup=leaderboard_kb(), parse_mode="HTML"
    )
    await call.answer()


@router.callback_query(F.data == "lb_referrals")
async def lb_referrals(call: CallbackQuery):
    users = await get_leaderboard(by="referrals", limit=10)
    my_user = await get_user(call.from_user.id)

    text = "🏆 <b>Top Referrers</b>\n\n"
    medals = ["🥇", "🥈", "🥉"]

    for i, u in enumerate(users, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        uname = f"@{u['username']}" if u["username"] else u["full_name"]
        text += f"{medal} {uname} — 👥 {u['referrals']:,} refs\n"

    if my_user:
        all_users = await get_leaderboard(by="referrals", limit=1000)
        my_rank = next((i+1 for i, u in enumerate(all_users) if u["user_id"] == call.from_user.id), None)
        if my_rank:
            text += f"\n👤 Your rank: <b>#{my_rank}</b> ({my_user['referrals']} refs)"

    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "lb_earners")
async def lb_earners(call: CallbackQuery):
    users = await get_leaderboard(by="total_earned", limit=10)
    my_user = await get_user(call.from_user.id)

    text = "⭐ <b>Top Earners</b>\n\n"
    medals = ["🥇", "🥈", "🥉"]

    for i, u in enumerate(users, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        uname = f"@{u['username']}" if u["username"] else u["full_name"]
        text += f"{medal} {uname} — ⭐ {u['total_earned']:,} Stars\n"

    if my_user:
        all_users = await get_leaderboard(by="total_earned", limit=1000)
        my_rank = next((i+1 for i, u in enumerate(all_users) if u["user_id"] == call.from_user.id), None)
        if my_rank:
            text += f"\n👤 Your rank: <b>#{my_rank}</b> ({my_user['total_earned']:,} Stars)"

    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()
