from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database import (get_user, get_total_users, get_pending_withdrawals,
                       ban_user, unban_user, add_task, update_balance, get_all_users)
from config import ADMIN_IDS

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


class AdminState(StatesGroup):
    broadcast_text = State()
    add_task_title = State()
    add_task_desc = State()
    add_task_reward = State()
    add_task_type = State()
    add_task_link = State()
    add_stars_user = State()
    add_stars_amount = State()


# ========== ADMIN PANEL ==========
@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        return

    total = await get_total_users()
    pending = await get_pending_withdrawals()

    text = (
        f"🛠 <b>Admin Panel</b>\n\n"
        f"👥 Total Users: <b>{total:,}</b>\n"
        f"💸 Pending Withdrawals: <b>{len(pending)}</b>\n\n"
        f"<b>Commands:</b>\n"
        f"/broadcast — Send message to all users\n"
        f"/addtask — Add new task\n"
        f"/pendingwd — View pending withdrawals\n"
        f"/banuser [id] — Ban a user\n"
        f"/unbanuser [id] — Unban a user\n"
        f"/addstars [id] [amount] — Add stars to user\n"
        f"/userinfo [id] — View user info\n"
        f"/stats — Bot statistics"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(Command("stats"))
async def admin_stats(message: Message):
    if not is_admin(message.from_user.id):
        return

    total = await get_total_users()
    pending = await get_pending_withdrawals()

    text = (
        f"📊 <b>Bot Statistics</b>\n\n"
        f"👥 Total Users: <b>{total:,}</b>\n"
        f"💸 Pending Withdrawals: <b>{len(pending)}</b>\n"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(Command("broadcast"))
async def start_broadcast(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer("📢 Send the message you want to broadcast to all users:")
    await state.set_state(AdminState.broadcast_text)


@router.message(AdminState.broadcast_text)
async def send_broadcast(message: Message, state: FSMContext):
    await state.clear()
    users = await get_all_users()
    sent = 0
    failed = 0

    progress_msg = await message.answer(f"📤 Sending to {len(users)} users...")

    for user_id in users:
        try:
            await message.bot.send_message(
                user_id,
                f"📢 <b>Announcement</b>\n\n{message.text}",
                parse_mode="HTML"
            )
            sent += 1
        except:
            failed += 1

    await progress_msg.edit_text(
        f"✅ Broadcast complete!\n\n"
        f"✅ Sent: {sent}\n❌ Failed: {failed}"
    )


@router.message(Command("pendingwd"))
async def pending_withdrawals(message: Message):
    if not is_admin(message.from_user.id):
        return

    pending = await get_pending_withdrawals()
    if not pending:
        await message.answer("✅ No pending withdrawals!")
        return

    from keyboards.inline import admin_withdraw_kb
    for w in pending:
        await message.answer(
            f"💸 <b>Withdrawal #{w['id']}</b>\n\n"
            f"👤 User ID: <code>{w['user_id']}</code>\n"
            f"📱 Username: {w['tg_username']}\n"
            f"⭐ Amount: <b>{w['amount']} Stars</b>\n"
            f"📅 Requested: {w['requested_at'][:16]}",
            reply_markup=admin_withdraw_kb(w["id"]),
            parse_mode="HTML"
        )


@router.message(Command("banuser"))
async def ban_user_cmd(message: Message):
    if not is_admin(message.from_user.id):
        return
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Usage: /banuser [user_id]")
        return
    try:
        uid = int(args[1])
        await ban_user(uid)
        await message.answer(f"🚫 User {uid} has been banned!")
    except:
        await message.answer("❌ Invalid user ID!")


@router.message(Command("unbanuser"))
async def unban_user_cmd(message: Message):
    if not is_admin(message.from_user.id):
        return
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Usage: /unbanuser [user_id]")
        return
    try:
        uid = int(args[1])
        await unban_user(uid)
        await message.answer(f"✅ User {uid} has been unbanned!")
    except:
        await message.answer("❌ Invalid user ID!")


@router.message(Command("addstars"))
async def add_stars_cmd(message: Message):
    if not is_admin(message.from_user.id):
        return
    args = message.text.split()
    if len(args) < 3:
        await message.answer("Usage: /addstars [user_id] [amount]")
        return
    try:
        uid = int(args[1])
        amount = int(args[2])
        await update_balance(uid, amount)
        await message.answer(f"✅ Added {amount} Stars to user {uid}!")
    except:
        await message.answer("❌ Invalid arguments!")


@router.message(Command("userinfo"))
async def user_info_cmd(message: Message):
    if not is_admin(message.from_user.id):
        return
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Usage: /userinfo [user_id]")
        return
    try:
        uid = int(args[1])
        user = await get_user(uid)
        if not user:
            await message.answer("❌ User not found!")
            return

        from utils.helpers import get_profile_text
        await message.answer(
            f"🔍 <b>User Info</b>\n\n" + get_profile_text(user),
            parse_mode="HTML"
        )
    except:
        await message.answer("❌ Invalid user ID!")


@router.message(Command("addtask"))
async def start_add_task(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await message.answer("📋 Enter task title:")
    await state.set_state(AdminState.add_task_title)


@router.message(AdminState.add_task_title)
async def task_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("📝 Enter task description:")
    await state.set_state(AdminState.add_task_desc)


@router.message(AdminState.add_task_desc)
async def task_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("⭐ Enter reward (Stars):")
    await state.set_state(AdminState.add_task_reward)


@router.message(AdminState.add_task_reward)
async def task_reward(message: Message, state: FSMContext):
    try:
        reward = int(message.text)
        await state.update_data(reward=reward)
        await message.answer("🔖 Enter task type (e.g. YouTube, Telegram, Website):")
        await state.set_state(AdminState.add_task_type)
    except:
        await message.answer("❌ Enter a valid number!")


@router.message(AdminState.add_task_type)
async def task_type(message: Message, state: FSMContext):
    await state.update_data(task_type=message.text)
    await message.answer("🔗 Enter task link (URL):")
    await state.set_state(AdminState.add_task_link)


@router.message(AdminState.add_task_link)
async def task_link(message: Message, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    await add_task(
        data["title"], data["description"],
        data["reward"], data["task_type"], message.text
    )
    await message.answer(
        f"✅ <b>Task Added!</b>\n\n"
        f"📌 {data['title']}\n"
        f"⭐ Reward: {data['reward']} Stars",
        parse_mode="HTML"
    )
