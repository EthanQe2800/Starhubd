# ⭐ StarEarn Telegram Bot

A full-featured Telegram referral earning bot with Stars reward system.

---

## 📁 File Structure

```
starbot/
├── main.py           ← Bot entry point
├── config.py         ← All settings (EDIT THIS FIRST)
├── database.py       ← Database logic
├── requirements.txt  ← Python packages
├── Procfile          ← Railway deploy config
├── railway.json      ← Railway settings
├── handlers/
│   ├── start.py      ← /start, channel check
│   ├── menu.py       ← Balance, referral, profile
│   ├── tasks.py      ← Task marketplace
│   ├── daily.py      ← Daily bonus + spin wheel
│   ├── leaderboard.py← Leaderboard
│   ├── withdraw.py   ← Withdrawal system
│   └── admin.py      ← Admin commands
├── keyboards/
│   └── inline.py     ← All buttons
└── utils/
    └── helpers.py    ← Helper functions
```

---

## ⚙️ SETUP GUIDE

### Step 1 — Edit config.py

Open `config.py` and change:

```python
# Your bot token from @BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# Your Telegram user ID (get from @userinfobot)
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "YOUR_USER_ID").split(",")]

# Add your 10 channel IDs and links
REQUIRED_CHANNELS = [
    {"id": -1001XXXXXXXXX, "name": "Channel 1", "link": "https://t.me/yourchannel"},
    ...
]

# Your YouTube channel
YOUTUBE_CHANNEL_LINK = "https://youtube.com/@yourchannel"
```

### How to get Channel ID?
1. Add @userinfobot to your channel
2. It will show the channel ID (starts with -100...)

---

### Step 2 — Deploy to Railway (FREE)

1. Go to https://github.com and create account
2. Create a new repository, upload all bot files
3. Go to https://railway.app
4. Sign up with GitHub
5. Click "New Project" → "Deploy from GitHub repo"
6. Select your repo
7. Go to "Variables" tab and add:
   - `BOT_TOKEN` = your bot token
   - `ADMIN_IDS` = your telegram user ID
8. Click Deploy ✅

---

## 🤖 Admin Commands

| Command | What it does |
|---|---|
| `/admin` | Open admin panel |
| `/stats` | Bot statistics |
| `/broadcast` | Send message to all users |
| `/addtask` | Add new task |
| `/pendingwd` | View pending withdrawals |
| `/banuser [id]` | Ban a user |
| `/unbanuser [id]` | Unban a user |
| `/addstars [id] [amount]` | Add stars to user |
| `/userinfo [id]` | View user details |

---

## ✨ Features

- ✅ 10-channel join verification
- ✅ Referral system (10 Stars per referral)
- ✅ Milestone rewards (10/50/100 referrals)
- ✅ Daily bonus with streak system
- ✅ Spin wheel (every 6 hours)
- ✅ Task marketplace
- ✅ Leaderboard (referrals + earners)
- ✅ Withdrawal system with admin approval
- ✅ YouTube subscription check
- ✅ Admin panel with broadcast
- ✅ Ban/unban system
- ✅ Badge system (Bronze/Silver/Gold/VIP)
- ✅ Anti-spam protection

---

## 📞 Support

Made with ❤️ by Claude
