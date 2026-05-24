import aiosqlite
import asyncio
from datetime import datetime, date

DB_PATH = "starbot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Users table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id      INTEGER PRIMARY KEY,
                username     TEXT,
                full_name    TEXT,
                balance      INTEGER DEFAULT 0,
                total_earned INTEGER DEFAULT 0,
                referrals    INTEGER DEFAULT 0,
                referred_by  INTEGER DEFAULT NULL,
                badge        TEXT DEFAULT '🥉 Bronze',
                streak       INTEGER DEFAULT 0,
                last_daily   TEXT DEFAULT NULL,
                joined_date  TEXT DEFAULT CURRENT_TIMESTAMP,
                is_banned    INTEGER DEFAULT 0,
                language     TEXT DEFAULT 'bn'
            )
        """)

        # Tasks table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                task_id      INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT,
                description  TEXT,
                reward       INTEGER,
                task_type    TEXT,
                task_link    TEXT,
                is_active    INTEGER DEFAULT 1,
                created_at   TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Completed tasks
        await db.execute("""
            CREATE TABLE IF NOT EXISTS completed_tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER,
                task_id    INTEGER,
                done_at    TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, task_id)
            )
        """)

        # Withdrawals
        await db.execute("""
            CREATE TABLE IF NOT EXISTS withdrawals (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER,
                amount       INTEGER,
                tg_username  TEXT,
                status       TEXT DEFAULT 'pending',
                requested_at TEXT DEFAULT CURRENT_TIMESTAMP,
                processed_at TEXT DEFAULT NULL
            )
        """)

        # Spin wheel logs
        await db.execute("""
            CREATE TABLE IF NOT EXISTS spin_logs (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id  INTEGER,
                reward   INTEGER,
                spun_at  TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.commit()
    print("✅ Database initialized!")


# ========== USER FUNCTIONS ==========

async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)) as cur:
            return await cur.fetchone()

async def create_user(user_id: int, username: str, full_name: str, referred_by: int = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT OR IGNORE INTO users (user_id, username, full_name, referred_by)
            VALUES (?, ?, ?, ?)
        """, (user_id, username, full_name, referred_by))
        await db.commit()

async def update_balance(user_id: int, amount: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE users SET balance = balance + ?, total_earned = total_earned + ?
            WHERE user_id = ? AND ? > 0
        """, (amount, amount, user_id, amount))
        # If deducting
        await db.execute("""
            UPDATE users SET balance = balance + ?
            WHERE user_id = ? AND ? < 0
        """, (amount, user_id, amount))
        await db.commit()

async def add_referral(referrer_id: int, reward: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE users SET referrals = referrals + 1,
                             balance = balance + ?,
                             total_earned = total_earned + ?
            WHERE user_id = ?
        """, (reward, reward, referrer_id))
        await db.commit()

async def update_badge(user_id: int, badge: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET badge=? WHERE user_id=?", (badge, user_id))
        await db.commit()

async def claim_daily(user_id: int, reward: int, streak: int):
    today = date.today().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE users SET balance=balance+?, total_earned=total_earned+?,
                             last_daily=?, streak=?
            WHERE user_id=?
        """, (reward, reward, today, streak, user_id))
        await db.commit()

async def get_leaderboard(by: str = "referrals", limit: int = 10):
    col = "referrals" if by == "referrals" else "total_earned"
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            f"SELECT * FROM users WHERE is_banned=0 ORDER BY {col} DESC LIMIT ?", (limit,)
        ) as cur:
            return await cur.fetchall()

async def get_total_users():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as cur:
            row = await cur.fetchone()
            return row[0]


# ========== TASK FUNCTIONS ==========

async def get_tasks():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM tasks WHERE is_active=1") as cur:
            return await cur.fetchall()

async def add_task(title, description, reward, task_type, task_link):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO tasks (title, description, reward, task_type, task_link)
            VALUES (?, ?, ?, ?, ?)
        """, (title, description, reward, task_type, task_link))
        await db.commit()

async def complete_task(user_id: int, task_id: int, reward: int):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute("""
                INSERT INTO completed_tasks (user_id, task_id) VALUES (?, ?)
            """, (user_id, task_id))
            await db.execute("""
                UPDATE users SET balance=balance+?, total_earned=total_earned+?
                WHERE user_id=?
            """, (reward, reward, user_id))
            await db.commit()
            return True
        except:
            return False  # Already completed

async def is_task_done(user_id: int, task_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id FROM completed_tasks WHERE user_id=? AND task_id=?",
            (user_id, task_id)
        ) as cur:
            return await cur.fetchone() is not None


# ========== WITHDRAWAL FUNCTIONS ==========

async def create_withdrawal(user_id: int, amount: int, tg_username: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO withdrawals (user_id, amount, tg_username) VALUES (?, ?, ?)
        """, (user_id, amount, tg_username))
        await db.execute("""
            UPDATE users SET balance=balance-? WHERE user_id=?
        """, (amount, user_id))
        await db.commit()

async def get_pending_withdrawals():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM withdrawals WHERE status='pending' ORDER BY requested_at"
        ) as cur:
            return await cur.fetchall()

async def update_withdrawal_status(wid: int, status: str):
    now = datetime.now().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE withdrawals SET status=?, processed_at=? WHERE id=?
        """, (status, now, wid))
        await db.commit()

async def get_user_withdrawals(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM withdrawals WHERE user_id=? ORDER BY requested_at DESC LIMIT 5",
            (user_id,)
        ) as cur:
            return await cur.fetchall()


# ========== SPIN FUNCTIONS ==========

async def log_spin(user_id: int, reward: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO spin_logs (user_id, reward) VALUES (?, ?)", (user_id, reward)
        )
        await db.execute("""
            UPDATE users SET balance=balance+?, total_earned=total_earned+?
            WHERE user_id=?
        """, (reward, reward, user_id))
        await db.commit()

async def get_last_spin(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT spun_at FROM spin_logs WHERE user_id=? ORDER BY spun_at DESC LIMIT 1",
            (user_id,)
        ) as cur:
            row = await cur.fetchone()
            return row[0] if row else None

# ========== ADMIN FUNCTIONS ==========

async def ban_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET is_banned=1 WHERE user_id=?", (user_id,))
        await db.commit()

async def unban_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET is_banned=0 WHERE user_id=?", (user_id,))
        await db.commit()

async def get_all_users():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE is_banned=0") as cur:
            return [row[0] for row in await cur.fetchall()]
