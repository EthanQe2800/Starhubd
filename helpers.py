from aiogram import Bot
from config import REQUIRED_CHANNELS
from datetime import date, datetime


async def check_user_joined_channels(bot: Bot, user_id: int) -> tuple[list, list]:
    """Returns (joined_channels, not_joined_channels)"""
    joined = []
    not_joined = []
    for ch in REQUIRED_CHANNELS:
        try:
            member = await bot.get_chat_member(ch["id"], user_id)
            if member.status in ("member", "administrator", "creator"):
                joined.append(ch)
            else:
                not_joined.append(ch)
        except:
            not_joined.append(ch)
    return joined, not_joined


def progress_bar(current: int, total: int, length: int = 10) -> str:
    filled = int((current / total) * length)
    bar = "█" * filled + "░" * (length - filled)
    return f"[{bar}] {current}/{total}"


def get_badge(referrals: int) -> str:
    if referrals >= 100:
        return "👑 VIP"
    elif referrals >= 50:
        return "🥇 Gold"
    elif referrals >= 10:
        return "🥈 Silver"
    else:
        return "🥉 Bronze"


def calculate_streak_reward(streak: int) -> int:
    from config import STREAK_REWARDS
    day = min(streak, 7)
    return STREAK_REWARDS.get(day, 5)


def can_claim_daily(last_daily: str) -> bool:
    if not last_daily:
        return True
    last = date.fromisoformat(last_daily)
    return last < date.today()


def format_stars(amount: int) -> str:
    return f"⭐ {amount:,} Stars"


def get_welcome_text(name: str, balance: int, referrals: int,
                     joined: int, total: int, badge: str) -> str:
    bar = progress_bar(joined, total)
    status = "✅ Fully Unlocked!" if joined == total else f"⚠️ Join all channels to unlock earning!"
    return (
        f"👋 Welcome, <b>{name}</b>!\n\n"
        f"🏅 Badge: {badge}\n"
        f"⭐ Balance: <b>{balance:,} Stars</b>\n"
        f"👥 Referrals: <b>{referrals}</b>\n\n"
        f"📌 Channel Progress:\n"
        f"{bar}\n\n"
        f"{status}"
    )


def get_profile_text(user) -> str:
    return (
        f"⚙️ <b>Your Profile</b>\n\n"
        f"🆔 User ID: <code>{user['user_id']}</code>\n"
        f"👤 Name: {user['full_name']}\n"
        f"🏅 Badge: {user['badge']}\n"
        f"⭐ Balance: <b>{user['balance']:,} Stars</b>\n"
        f"💰 Total Earned: {user['total_earned']:,} Stars\n"
        f"👥 Referrals: {user['referrals']}\n"
        f"🔥 Streak: {user['streak']} days\n"
        f"📅 Joined: {user['joined_date'][:10]}"
    )
