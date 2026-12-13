import sqlite3
from rubika_api import RubikaAPI

bot = RubikaAPI()
DB = "hamwd.db"

LOCKS = [
    ("🔗 لینک", "link"),
    ("👤 یوزرنیم", "username"),
    ("#️⃣ هشتگ", "hashtag"),
    ("🤖 ربات", "bot"),
    ("📞 شماره", "phone"),
    ("📢 منشن", "mention"),
    ("🖼 ویرایش رسانه", "media_edit"),
    ("📊 نظرسنجی", "poll"),
    ("🔘 اینلاین", "inline"),
    ("📝 عنوان", "title"),
    ("📍 لوکیشن", "location"),
    ("👥 مخاطب", "contact"),
    ("🤬 فحش", "badwords"),
    ("🙈 اسپویلر", "spoiler"),
    ("🔤 انگلیسی", "english"),
    ("🌐 زبان‌ها", "languages"),
    ("⚔️ اتک", "attack"),
    ("📨 فوروارد کانال", "channel_forward"),
    ("📨 فوروارد کاربر", "user_forward"),
    ("💎 ریچ", "rich"),
    ("☑️ چک‌لیست", "checklist"),
    ("📷 رسانه", "media"),
]

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                chat_id TEXT,
                name TEXT,
                value TEXT,
                PRIMARY KEY(chat_id, name)
            )
        """)

def get_lock(chat_id, name):
    with sqlite3.connect(DB) as con:
        row = con.execute(
            "SELECT value FROM settings WHERE chat_id=? AND name=?",
            (str(chat_id), name)
        ).fetchone()
    return row[0] == "on" if row else False

def toggle_lock(chat_id, name):
    new_value = not get_lock(chat_id, name)
    with sqlite3.connect(DB) as con:
        con.execute("""
            INSERT INTO settings(chat_id,name,value)
            VALUES(?,?,?)
            ON CONFLICT(chat_id,name)
            DO UPDATE SET value=excluded.value
        """, (str(chat_id), name, "on" if new_value else "off"))
    return new_value

def main_menu(chat_id):
    keypad = bot.make_keypad([
        [("🔐 مدیریت قفل‌ها", "locks"), ("🎮 بازی‌ها", "games")],
        [("💬 پاسخ خودکار", "replies"), ("🤖 هوش مصنوعی", "ai")],
        [("👥 مدیریت اعضا", "members"), ("📊 آمار گروه", "stats")],
        [("⚙️ تنظیمات ربات", "settings"), ("📨 دعوت و عضویت", "invite")]
    ])
    return bot.send_message(
        chat_id, "👑 پنل مدیریت HaMwD Bot ❤️", keypad=keypad
    )

def open_panel(chat_id, section):
    if section == "locks":
        rows = []
        for label, name in LOCKS:
            status = "✅️" if get_lock(chat_id, name) else "❌️"
            rows.append([(f"{status} {label}", "lock_" + name)])
        rows.append([("🔙 بازگشت", "home")])
        return bot.send_message(
            chat_id,
            "🔐 مدیریت قفل‌ها\n\nبرای تغییر وضعیت هر قفل روی آن بزن:",
            keypad=bot.make_keypad(rows)
        )

    menus = {
        "games": ("🎮 بازی‌ها", [
            [("منچ", "game_manch"), ("حکم", "game_hokm")],
            [("بیلیارد", "game_billiard"), ("نبرد تانک‌ها", "game_tank")],
            [("بولینگ", "game_bowling"), ("تخته نرد", "game_backgammon")],
            [("مافیا", "game_mafia"), ("شطرنج", "game_chess")],
            [("🔙 بازگشت", "home")]
        ]),
        "settings": ("⚙️ تنظیمات ربات", [
            [("📢 عضویت اجباری", "force_join"), ("🔗 لینک کانال", "channel_link")],
            [("👥 لینک گروه دعوت", "group_link"), ("🔢 تعداد دعوت", "ref_count")],
            [("🔙 بازگشت", "home")]
        ]),
        "invite": ("📨 دعوت و عضویت", [
            [("📋 درخواست‌ها", "requests"), ("📊 آمار دعوت", "ref_stats")],
            [("🔙 بازگشت", "home")]
        ]),
        "replies": ("💬 پاسخ خودکار", [
            [("➕ افزودن پاسخ", "add_reply"), ("📋 فهرست پاسخ‌ها", "list_replies")],
            [("🔙 بازگشت", "home")]
        ]),
        "ai": ("🤖 هوش مصنوعی", [
            [("روشن/خاموش", "ai_toggle"), ("تنظیم اتصال", "ai_config")],
            [("🔙 بازگشت", "home")]
        ]),
        "members": ("👥 مدیریت اعضا", [[("🔙 بازگشت", "home")]]),
        "stats": ("📊 آمار گروه", [[("🔙 بازگشت", "home")]])
    }

    title, rows = menus.get(section, ("پنل", [[("🔙 بازگشت", "home")]]))
    return bot.send_message(chat_id, title, keypad=bot.make_keypad(rows))

def handle_lock(chat_id, button_id):
    name = button_id[5:]
    valid = {item[1] for item in LOCKS}
    if name not in valid:
        return
    enabled = toggle_lock(chat_id, name)
    print("LOCK:", name, "ON" if enabled else "OFF")
    open_panel(chat_id, "locks")

init_db()
