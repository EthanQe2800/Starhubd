from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from database import get_user, create_user, add_referral, update_badge, get_total_users
from keyboards.inline import main_menu_kb, channel_join_kb, back_kb
from utils.helpers import (check_user_joined_channels, get_welcome_text,
                            get_badge, progress_bar)
from config import REQUIRED_CHANNELS, REFERRAL_REWARD, REFERRAL_MILESTONES

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    user_id = message.from_user.id
    name = message.from_user.full_name
    username = message.from_user.username or ""

    # Extract referral
    args = message.text.split()
    ref_id = None
    if len(args) > 1:
        try:
            ref_id = int(args[1])
            if ref_id == user_id:
                ref_id = None
        except:
            ref_id = None

    # Create user if new
    existing = await get_user(user_id)
    is_new = existing is None

    if is_new:
        await create_user(user_id, username, name, ref_id)

    user = await get_user(user_id)

    if user["is_banned"]:
        await message.answer("🚫 You have been banned from this bot.")
        return

    # Check channels
    joined, not_joined = await check_user_joined_channels(message.bot, user_id)
    total = len(REQUIRED_CHANNELS)
    joined_count = len(joined)

    if not_joined:
        bar = progress_bar(joined_count, total)
        text = (
            f"👋 <b>Hello, {name}!</b>\n\n"
            f"📌 <b>Join Required Channels First</b>\n\n"
        )
        for ch in REQUIRED_CHANNELS:
            status = "✅" if ch in joined else "❌"
            text += f"{status} {ch['name']}\n"
        text += f"\n📊 Progress: {bar}\n\n"
        text += "⚠️ <b>Join all 10 channels to unlock the bot!</b>"

        await message.answer(text, reply_markup=channel_join_kb(not_joined), parse_mode="HTML")
        return

    # All channels joined — reward referrer if new
    if is_new and ref_id:
        referrer = await get_user(ref_id)
        if referrer and not referrer["is_banned"]:
            await add_referral(ref_id, REFERRAL_REWARD)
            updated_ref = await get_user(ref_id)
            new_refs = updated_ref["referrals"]

            # Badge update
            badge = get_badge(new_refs)
            await update_badge(ref_id, badge)

            # Milestone bonus
            if new_refs in REFERRAL_MILESTONES:
                milestone = REFERRAL_MILESTONES[new_refs]
                from database import update_balance
                await update_balance(ref_id, milestone["bonus"])
                try:
                    await message.bot.send_message(
                        ref_id,
                        f"🎉 <b>Milestone Unlocked!</b>\n\n"
                        f"You reached <b>{new_refs} referrals</b>!\n"
                        f"🎁 Bonus: +{milestone['bonus']} Stars\n"
                        f"🏅 Badge upgraded to: {milestone['badge']}",
                        parse_mode="HTML"
                    )
                except:
                    pass
            else:
                try:
                    await message.bot.send_message(
                        ref_id,
                        f"🎉 New referral! <b>{name}</b> joined using your link.\n"
                        f"⭐ You earned <b>+{REFERRAL_REWARD} Stars</b>!\n"
                        f"👥 Total referrals: <b>{new_refs}</b>",
                        parse_mode="HTML"
                    )
                except:
                    pass

    total_users = await get_total_users()
    welcome = get_welcome_text(
        name, user["balance"], user["referrals"],
        joined_count, total, user["badge"]
    )
    welcome += f"\n\n👤 <b>Total Members:</b> {total_users:,}"

    await message.answer(welcome, reply_markup=main_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "check_channels")
async def check_channels(call: CallbackQuery):
    user_id = call.from_user.id
    user = await get_user(user_id)

    if user and user["is_banned"]:
        await call.answer("🚫 You are banned!", show_alert=True)
        return

    joined, not_joined = await check_user_joined_channels(call.bot, user_id)
    total = len(REQUIRED_CHANNELS)
    joined_count = len(joined)

    if not_joined:
        bar = progress_bar(joined_count, total)
        text = f"📌 <b>Channel Status</b>\n\n"
        for ch in REQUIRED_CHANNELS:
            status = "✅" if ch in joined else "❌"
            text += f"{status} {ch['name']}\n"
        text += f"\n📊 Progress: {bar}\n\n"
        text += "⚠️ Still need to join all channels!"

        await call.message.edit_text(
            text, reply_markup=channel_join_kb(not_joined), parse_mode="HTML"
        )
        await call.answer("❌ Not all channels joined yet!")
    else:
        await call.answer("✅ All channels verified!")
        name = call.from_user.full_name
        user = await get_user(user_id)
        total_users = await get_total_users()
        welcome = get_welcome_text(
            name, user["balance"], user["referrals"],
            joined_count, total, user["badge"]
        )
        welcome += f"\n\n👤 <b>Total Members:</b> {total_users:,}"
        await call.message.edit_text(welcome, reply_markup=main_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "main_menu")
async def main_menu(call: CallbackQuery):
    user = await get_user(call.from_user.id)
    if not user:
        await call.answer("Please send /start first!", show_alert=True)
        return

    joined, not_joined = await check_user_joined_channels(call.bot, call.from_user.id)
    total = len(REQUIRED_CHANNELS)

    welcome = get_welcome_text(
        call.from_user.full_name, user["balance"], user["referrals"],
        len(joined), total, user["badge"]
    )
    await call.message.edit_text(welcome, reply_markup=main_menu_kb(), parse_mode="HTML")
    await call.answer()
