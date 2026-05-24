import random
from aiogram import Router, F
from aiogram.types import CallbackQuery
from datetime import datetime, timezone

from database import get_user, claim_daily, log_spin, get_last_spin
from keyboards.inline import back_kb
from utils.helpers import can_claim_daily, calculate_streak_reward

router = Router()

SPIN_REWARDS = [5, 10, 15, 20, 25, 50, 3, 8]
SPIN_WEIGHTS = [25, 20, 18, 15, 10, 2, 5, 5]


@router.callback_query(F.data == "daily")
async def daily_bonus(call: CallbackQuery):
    user_id = call.from_user.id
    user = await get_user(user_id)

    if not user:
        await call.answer("Send /start first!", show_alert=True)
        return

    if not can_claim_daily(user["last_daily"]):
        text = (
            f"🎁 <b>Daily Bonus</b>\n\n"
            f"⏰ Already claimed today!\n\n"
            f"🔥 Current Streak: <b>{user['streak']} days</b>\n"
            f"⏳ Come back tomorrow for more Stars!\n\n"
            f"💡 Keep your streak going for bigger rewards!\n"
            f"Day 7 streak = <b>+25 Stars</b>!"
        )
        await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
        await call.answer("⏰ Already claimed today!")
        return

    # Calculate streak
    last = user["last_daily"]
    from datetime import date
    yesterday = date.today().isoformat()

    current_streak = user["streak"]
    if last:
        from datetime import date, timedelta
        last_date = date.fromisoformat(last)
        diff = (date.today() - last_date).days
        if diff == 1:
            current_streak += 1
        elif diff > 1:
            current_streak = 1
    else:
        current_streak = 1

    reward = calculate_streak_reward(current_streak)
    await claim_daily(user_id, reward, current_streak)

    streak_bar = "🔥" * min(current_streak, 7)
    day_label = f"Day {min(current_streak, 7)}/7"

    text = (
        f"🎁 <b>Daily Bonus Claimed!</b>\n\n"
        f"⭐ Reward: <b>+{reward} Stars</b>\n"
        f"🔥 Streak: {streak_bar} ({day_label})\n\n"
    )

    if current_streak >= 7:
        text += "🏆 <b>7-Day Streak Complete! Max bonus!</b>\n\n"
    else:
        next_reward = calculate_streak_reward(current_streak + 1)
        text += f"💡 Tomorrow: <b>+{next_reward} Stars</b>\n\n"

    updated = await get_user(user_id)
    text += f"💰 Balance: <b>{updated['balance']:,} Stars</b>"

    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer(f"✅ +{reward} Stars claimed!")


@router.callback_query(F.data == "spin")
async def spin_wheel(call: CallbackQuery):
    user_id = call.from_user.id
    user = await get_user(user_id)

    if not user:
        await call.answer("Send /start first!", show_alert=True)
        return

    # Check last spin (once per 6 hours)
    last_spin = await get_last_spin(user_id)
    if last_spin:
        from datetime import datetime
        last_dt = datetime.fromisoformat(last_spin)
        now = datetime.now()
        diff_hours = (now - last_dt).total_seconds() / 3600
        if diff_hours < 6:
            remaining = 6 - diff_hours
            h = int(remaining)
            m = int((remaining - h) * 60)
            await call.message.edit_text(
                f"🎰 <b>Spin Wheel</b>\n\n"
                f"⏰ Next spin available in: <b>{h}h {m}m</b>\n\n"
                f"💡 Spin every 6 hours to earn free Stars!",
                reply_markup=back_kb(), parse_mode="HTML"
            )
            await call.answer("⏰ Spin not available yet!")
            return

    # Spin!
    reward = random.choices(SPIN_REWARDS, weights=SPIN_WEIGHTS, k=1)[0]
    await log_spin(user_id, reward)

    # Fun spin animation text
    spin_frames = ["🎰 Spinning...", f"🎲 You got..."]
    slots = ["⭐", "💎", "🌟", "✨", "🎁", "💰", "🔥", "🎯"]
    s1, s2, s3 = random.choices(slots, k=3)

    updated = await get_user(user_id)
    text = (
        f"🎰 <b>Spin Result!</b>\n\n"
        f"┌──────────────┐\n"
        f"│  {s1}  {s2}  {s3}   │\n"
        f"└──────────────┘\n\n"
        f"🎉 You won: <b>+{reward} Stars!</b>\n\n"
        f"💰 Balance: <b>{updated['balance']:,} Stars</b>\n"
        f"⏰ Next spin: <b>6 hours</b>"
    )

    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer(f"🎉 You won +{reward} Stars!")
