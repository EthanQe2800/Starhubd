from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import (get_user, create_withdrawal, get_pending_withdrawals,
                       update_withdrawal_status, get_user_withdrawals)
from keyboards.inline import withdraw_kb, youtube_kb, confirm_withdraw_kb, back_kb, admin_withdraw_kb
from config import MIN_WITHDRAW_STARS, MIN_WITHDRAW_REFS, ADMIN_IDS

router = Router()


class WithdrawState(StatesGroup):
    waiting_amount = State()
    waiting_username = State()
    confirm = State()


@router.callback_query(F.data == "withdraw")
async def withdraw_menu(call: CallbackQuery):
    user = await get_user(call.from_user.id)
    if not user:
        await call.answer("Send /start first!", show_alert=True)
        return

    text = (
        f"💸 <b>Withdrawal</b>\n\n"
        f"⭐ Your Balance: <b>{user['balance']:,} Stars</b>\n"
        f"👥 Your Referrals: <b>{user['referrals']}</b>\n\n"
        f"━━━━━━━━━━━━━━━━━\n"
        f"✅ Requirements:\n"
        f"• Min. Stars: <b>{MIN_WITHDRAW_STARS}</b>\n"
        f"• Min. Referrals: <b>{MIN_WITHDRAW_REFS}</b>\n"
        f"• YouTube subscribed: ✅ Required\n\n"
    )

    eligible = (user["balance"] >= MIN_WITHDRAW_STARS and
                user["referrals"] >= MIN_WITHDRAW_REFS)

    if eligible:
        text += "✅ <b>You are eligible to withdraw!</b>"
    else:
        missing = []
        if user["balance"] < MIN_WITHDRAW_STARS:
            need = MIN_WITHDRAW_STARS - user["balance"]
            missing.append(f"⭐ Need {need} more Stars")
        if user["referrals"] < MIN_WITHDRAW_REFS:
            need = MIN_WITHDRAW_REFS - user["referrals"]
            missing.append(f"👥 Need {need} more referrals")
        text += "❌ <b>Not eligible yet:</b>\n" + "\n".join(missing)

    await call.message.edit_text(text, reply_markup=withdraw_kb(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "req_withdraw")
async def request_withdraw(call: CallbackQuery, state: FSMContext):
    user = await get_user(call.from_user.id)

    if user["balance"] < MIN_WITHDRAW_STARS:
        await call.answer(
            f"❌ Need at least {MIN_WITHDRAW_STARS} Stars!", show_alert=True
        )
        return

    if user["referrals"] < MIN_WITHDRAW_REFS:
        await call.answer(
            f"❌ Need at least {MIN_WITHDRAW_REFS} referrals!", show_alert=True
        )
        return

    # Show YouTube requirement first
    await call.message.edit_text(
        f"📺 <b>YouTube Subscription Required</b>\n\n"
        f"To withdraw, you must subscribe to our YouTube channel.\n\n"
        f"1️⃣ Click the button below to subscribe\n"
        f"2️⃣ Come back and tap 'I Subscribed'",
        reply_markup=youtube_kb(), parse_mode="HTML"
    )
    await call.answer()


@router.callback_query(F.data == "yt_subscribed")
async def yt_subscribed(call: CallbackQuery, state: FSMContext):
    user = await get_user(call.from_user.id)

    await call.message.edit_text(
        f"💸 <b>Enter Withdrawal Amount</b>\n\n"
        f"💰 Available: <b>{user['balance']:,} Stars</b>\n"
        f"📌 Minimum: <b>{MIN_WITHDRAW_STARS} Stars</b>\n\n"
        f"Please type the amount you want to withdraw:",
        reply_markup=back_kb(), parse_mode="HTML"
    )
    await state.set_state(WithdrawState.waiting_amount)
    await call.answer()


@router.message(WithdrawState.waiting_amount)
async def process_amount(message: Message, state: FSMContext):
    try:
        amount = int(message.text.strip())
    except:
        await message.answer("❌ Please enter a valid number!")
        return

    user = await get_user(message.from_user.id)

    if amount < MIN_WITHDRAW_STARS:
        await message.answer(f"❌ Minimum withdrawal is {MIN_WITHDRAW_STARS} Stars!")
        return

    if amount > user["balance"]:
        await message.answer(f"❌ Insufficient balance! You have {user['balance']} Stars.")
        return

    await state.update_data(amount=amount)
    await message.answer(
        f"💸 Amount: <b>{amount} Stars</b>\n\n"
        f"Now send your <b>Telegram username</b> (e.g. @yourusername):",
        parse_mode="HTML"
    )
    await state.set_state(WithdrawState.waiting_username)


@router.message(WithdrawState.waiting_username)
async def process_username(message: Message, state: FSMContext):
    username = message.text.strip()
    data = await state.get_data()
    amount = data["amount"]

    await state.update_data(username=username)

    await message.answer(
        f"💸 <b>Confirm Withdrawal</b>\n\n"
        f"⭐ Amount: <b>{amount} Stars</b>\n"
        f"👤 Send to: <b>{username}</b>\n\n"
        f"Are you sure?",
        reply_markup=confirm_withdraw_kb(amount), parse_mode="HTML"
    )
    await state.set_state(WithdrawState.confirm)


@router.callback_query(F.data.startswith("confirm_wd_"))
async def confirm_withdrawal(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    amount = data.get("amount")
    username = data.get("username")

    if not amount or not username:
        await call.answer("Session expired. Try again!", show_alert=True)
        await state.clear()
        return

    user = await get_user(call.from_user.id)
    if user["balance"] < amount:
        await call.answer("❌ Insufficient balance!", show_alert=True)
        await state.clear()
        return

    await create_withdrawal(call.from_user.id, amount, username)
    await state.clear()

    await call.message.edit_text(
        f"✅ <b>Withdrawal Requested!</b>\n\n"
        f"⭐ Amount: <b>{amount} Stars</b>\n"
        f"👤 Username: {username}\n"
        f"📊 Status: <b>⏳ Pending</b>\n\n"
        f"⏰ Processing time: 24-48 hours\n"
        f"📌 Admin will contact you via Telegram.",
        reply_markup=back_kb(), parse_mode="HTML"
    )

    # Notify admins
    for admin_id in ADMIN_IDS:
        try:
            from database import get_pending_withdrawals
            pending = await get_pending_withdrawals()
            last = pending[-1] if pending else None
            if last:
                await call.bot.send_message(
                    admin_id,
                    f"💸 <b>New Withdrawal Request!</b>\n\n"
                    f"👤 User: {call.from_user.full_name} ({call.from_user.id})\n"
                    f"📱 Username: {username}\n"
                    f"⭐ Amount: {amount} Stars\n"
                    f"🆔 Request ID: #{last['id']}",
                    reply_markup=admin_withdraw_kb(last["id"]),
                    parse_mode="HTML"
                )
        except:
            pass

    await call.answer("✅ Request submitted!")


@router.callback_query(F.data == "withdraw_history")
async def withdraw_history(call: CallbackQuery):
    history = await get_user_withdrawals(call.from_user.id)

    if not history:
        await call.message.edit_text(
            "📜 <b>Withdrawal History</b>\n\nNo withdrawals yet.",
            reply_markup=back_kb(), parse_mode="HTML"
        )
        await call.answer()
        return

    text = "📜 <b>Withdrawal History</b>\n\n"
    status_emoji = {"pending": "⏳", "approved": "✅", "rejected": "❌", "paid": "💰"}

    for w in history:
        emoji = status_emoji.get(w["status"], "❓")
        text += (
            f"{emoji} <b>{w['amount']} Stars</b> — {w['status'].upper()}\n"
            f"   📅 {w['requested_at'][:10]}\n"
            f"   👤 {w['tg_username']}\n\n"
        )

    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()


# ========== ADMIN APPROVAL ==========
@router.callback_query(F.data.startswith("approve_"))
async def approve_withdrawal(call: CallbackQuery):
    if call.from_user.id not in ADMIN_IDS:
        await call.answer("❌ Admin only!", show_alert=True)
        return

    wid = int(call.data.split("_")[1])
    await update_withdrawal_status(wid, "paid")

    await call.message.edit_text(
        call.message.text + "\n\n✅ <b>APPROVED & MARKED AS PAID</b>",
        parse_mode="HTML"
    )
    await call.answer("✅ Approved!")


@router.callback_query(F.data.startswith("reject_"))
async def reject_withdrawal(call: CallbackQuery):
    if call.from_user.id not in ADMIN_IDS:
        await call.answer("❌ Admin only!", show_alert=True)
        return

    wid = int(call.data.split("_")[1])

    # Refund
    from database import get_pending_withdrawals
    import aiosqlite
    async with aiosqlite.connect("starbot.db") as db:
        async with db.execute("SELECT * FROM withdrawals WHERE id=?", (wid,)) as cur:
            w = await cur.fetchone()
        if w:
            await db.execute(
                "UPDATE users SET balance=balance+? WHERE user_id=?", (w[2], w[1])
            )
            await db.commit()

    await update_withdrawal_status(wid, "rejected")
    await call.message.edit_text(
        call.message.text + "\n\n❌ <b>REJECTED — Stars refunded</b>",
        parse_mode="HTML"
    )
    await call.answer("❌ Rejected & refunded!")
