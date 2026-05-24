from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import REQUIRED_CHANNELS, YOUTUBE_CHANNEL_LINK, YOUTUBE_CHANNEL_NAME


def main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💰 Balance", callback_data="balance"),
            InlineKeyboardButton(text="👥 Referral", callback_data="referral"),
        ],
        [
            InlineKeyboardButton(text="📋 Tasks", callback_data="tasks"),
            InlineKeyboardButton(text="🎁 Daily Bonus", callback_data="daily"),
        ],
        [
            InlineKeyboardButton(text="🎰 Spin Wheel", callback_data="spin"),
            InlineKeyboardButton(text="🏆 Leaderboard", callback_data="leaderboard"),
        ],
        [
            InlineKeyboardButton(text="💸 Withdraw", callback_data="withdraw"),
            InlineKeyboardButton(text="⚙️ Profile", callback_data="profile"),
        ],
        [
            InlineKeyboardButton(text="📢 News", callback_data="news"),
            InlineKeyboardButton(text="🆘 Support", callback_data="support"),
        ],
    ])


def channel_join_kb(not_joined: list):
    buttons = []
    for ch in not_joined:
        buttons.append([InlineKeyboardButton(
            text=f"➡️ Join {ch['name']}", url=ch['link']
        )])
    buttons.append([InlineKeyboardButton(
        text="✅ Check Again", callback_data="check_channels"
    )])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def back_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu")]
    ])


def task_kb(tasks):
    buttons = []
    for task in tasks:
        buttons.append([InlineKeyboardButton(
            text=f"📌 {task['title']} — ⭐{task['reward']}",
            callback_data=f"task_{task['task_id']}"
        )])
    buttons.append([InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def task_action_kb(task_id, task_link, is_done):
    if is_done:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Already Completed", callback_data="already_done")],
            [InlineKeyboardButton(text="🔙 Back to Tasks", callback_data="tasks")],
        ])
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔗 Go to Task", url=task_link)],
        [InlineKeyboardButton(text="✅ Mark as Done", callback_data=f"done_{task_id}")],
        [InlineKeyboardButton(text="🔙 Back to Tasks", callback_data="tasks")],
    ])


def withdraw_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Request Withdrawal", callback_data="req_withdraw")],
        [InlineKeyboardButton(text="📜 My History", callback_data="withdraw_history")],
        [InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu")],
    ])


def leaderboard_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👥 Top Referrers", callback_data="lb_referrals"),
            InlineKeyboardButton(text="⭐ Top Earners", callback_data="lb_earners"),
        ],
        [InlineKeyboardButton(text="🏠 Main Menu", callback_data="main_menu")],
    ])


def admin_withdraw_kb(wid: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Approve", callback_data=f"approve_{wid}"),
            InlineKeyboardButton(text="❌ Reject", callback_data=f"reject_{wid}"),
        ]
    ])


def youtube_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"▶️ Subscribe {YOUTUBE_CHANNEL_NAME}", url=YOUTUBE_CHANNEL_LINK)],
        [InlineKeyboardButton(text="✅ I Subscribed", callback_data="yt_subscribed")],
    ])


def confirm_withdraw_kb(amount):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Confirm", callback_data=f"confirm_wd_{amount}"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="main_menu"),
        ]
    ])
