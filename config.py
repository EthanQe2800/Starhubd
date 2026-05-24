import os

# ========== BOT CONFIG ==========
BOT_TOKEN = os.getenv("BOT_TOKEN", "8873531280:AAFruQtrEQZrno58rJxqzrTGmphdtEXKRFg")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "6814149557").split(",")]

# ========== REQUIRED CHANNELS (10টা চ্যানেল যোগ করো) ==========
REQUIRED_CHANNELS = [
    {"id": -1001000000001, "name": "📢 Channel 1", "link": "https://t.me/+O5WWlWDJp8NmNDY9"},
    {"id": -1001000000002, "name": "📢 Channel 2", "link": "https://t.me/yourchannel2"},
    {"id": -1001000000003, "name": "📢 Channel 3", "link": "https://t.me/yourchannel3"},
    {"id": -1001000000004, "name": "📢 Channel 4", "link": "https://t.me/yourchannel4"},
    {"id": -1001000000005, "name": "📢 Channel 5", "link": "https://t.me/yourchannel5"},
    {"id": -1001000000006, "name": "📢 Channel 6", "link": "https://t.me/yourchannel6"},
    {"id": -1001000000007, "name": "📢 Channel 7", "link": "https://t.me/yourchannel7"},
    {"id": -1001000000008, "name": "📢 Channel 8", "link": "https://t.me/yourchannel8"},
    {"id": -1001000000009, "name": "📢 Channel 9", "link": "https://t.me/yourchannel9"},
    {"id": -1001000000010, "name": "📢 Channel 10", "link": "https://t.me/yourchannel10"},
]

# ========== YOUTUBE ==========
YOUTUBE_CHANNEL_LINK = "https://www.youtube.com/@C_F___EDITZ"
YOUTUBE_CHANNEL_NAME = "C_F___EDITZ"

# ========== REWARDS ==========
REFERRAL_REWARD = 10        # প্রতি রেফারে ১০ স্টার
DAILY_BONUS_BASE = 5        # প্রতিদিন ৫ স্টার
MIN_WITHDRAW_STARS = 500    # মিনিমাম ৫০০ স্টার
MIN_WITHDRAW_REFS = 25      # মিনিমাম ২৫ রেফার

# ========== MILESTONES ==========
REFERRAL_MILESTONES = {
    10:  {"bonus": 50,  "badge": "🥈 Silver"},
    50:  {"bonus": 200, "badge": "🥇 Gold"},
    100: {"bonus": 500, "badge": "👑 VIP"},
}

# ========== STREAK REWARDS ==========
STREAK_REWARDS = {
    1: 5, 2: 5, 3: 8, 4: 8, 5: 10, 6: 10, 7: 25
}
