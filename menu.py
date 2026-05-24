from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from database import get_user
from keyboards.inline import back_kb
from utils.helpers import get_profile_text

router = Router()


@router.callback_query(F.data == "balance")
async def show_balance(call: CallbackQuery):
    user = await get_user(call.from_user.id)
    if not user:
        await call.answer("Send /start first!", show_alert=True)
        return

    text = (
        f"💰 <b>Your Balance</b>\n\n"
        f"⭐ Current Balance: <b>{user['balance']:,} Stars</b>\n"
        f"💰 Total Earned: <b>{user['total_earned']:,} Stars</b>\n"
        f"👥 Referrals: <b>{user['referrals']}</b>\n\n"
        f"💸 Min. Withdraw: <b>500 Stars</b>\n"
        f"📋 Min. Referrals for Withdraw: <b>25</b>"
    )
    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "referral")
async def show_referral(call: CallbackQuery):
    user_id = call.from_user.id
    user = await get_user(user_id)
    if not user:
        await call.answer("Send /start first!", show_alert=True)
        return

    bot_info = await call.bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start={user_id}"

    refs = user["referrals"]
    # Next milestone
    milestones = [10, 50, 100]
    next_milestone = next((m for m in milestones if m > refs), None)
    milestone_text = f"🎯 Next milestone: <b>{next_milestone} referrals</b>" if next_milestone else "🏆 Max milestone reached!"

    text = (
        f"👥 <b>Your Referral Info</b>\n\n"
        f"🔗 Your Link:\n<code>{ref_link}</code>\n\n"
        f"👤 Total Referrals: <b>{refs}</b>\n"
        f"⭐ Earned from Refs: <b>{refs * 10:,} Stars</b>\n\n"
        f"{milestone_text}\n\n"
        f"━━━━━━━━━━━━━━━━━\n"
        f"🎁 <b>Milestone Rewards:</b>\n"
        f"10 refs → +50 Stars + 🥈 Silver\n"
        f"50 refs → +200 Stars + 🥇 Gold\n"
        f"100 refs → +500 Stars + 👑 VIP\n\n"
        f"💡 Share your link and earn <b>10 Stars</b> per referral!"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📤 Share Link",
            url=f"https://t.me/share/url?url={ref_link}&text=🌟 Join this bot and earn Telegram Stars!"
        )],
        [InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu")],
    ])

    await call.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "profile")
async def show_profile(call: CallbackQuery):
    user = await get_user(call.from_user.id)
    if not user:
        await call.answer("Send /start first!", show_alert=True)
        return

    text = get_profile_text(user)
    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "news")
async def show_news(call: CallbackQuery):
    text = (
        f"📢 <b>Latest News</b>\n\n"
        f"🆕 Bot is now live! Start earning Stars.\n"
        f"🎁 Daily bonus available every day!\n"
        f"🏆 Leaderboard resets every Sunday.\n\n"
        f"📌 Stay active to earn more rewards!"
    )
    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "support")
async def show_support(call: CallbackQuery):
    text = (
        f"🆘 <b>Support</b>\n\n"
        f"Having issues? Contact our support team:\n\n"
        f"👤 Admin: @youradminusername\n"
        f"📧 Response time: Within 24 hours\n\n"
        f"📋 <b>Common Issues:</b>\n"
        f"• Balance not updated → Wait 1 min\n"
        f"• Channel not verified → Rejoin channel\n"
        f"• Withdrawal pending → Wait 48hrs\n\n"
        f"Please include your User ID when contacting support!\n"
        f"🆔 Your ID: <code>{call.from_user.id}</code>"
    )
    await call.message.edit_text(text, reply_markup=back_kb(), parse_mode="HTML")
    await call.answer()
