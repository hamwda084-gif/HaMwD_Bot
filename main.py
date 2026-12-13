import time
from config import BOT_NAME, BOT_MANAGER
from rubika_api import RubikaAPI
from panel import main_menu, open_panel

bot = RubikaAPI()

def is_manager(sender):
    return bool(BOT_MANAGER) and str(sender) == str(BOT_MANAGER)

def handle_message(update):
    inline = update.get("inline_message") or {}

    # کلیک دکمه شیشه‌ای
    if inline:
        sender = inline.get("sender_id", "")
        aux = inline.get("aux_data") or {}
        button_id = aux.get("button_id", "")
        chat_id = inline.get("chat_id") or update.get("chat_id")

        if not chat_id:
            print("Inline event without chat_id:", update)
            return

        if not is_manager(sender):
            bot.send_message(chat_id, "⛔ فقط مدیر اصلی اجازه استفاده از پنل را دارد.")
            return

        if button_id == "home":
            main_menu(chat_id)
        elif button_id.startswith("lock_"):
            from panel import handle_lock
            handle_lock(chat_id, button_id)
        elif button_id in (
            "locks", "games", "settings", "invite",
            "replies", "ai", "members", "stats"
        ):
            open_panel(chat_id, button_id)
        else:
            bot.send_message(
                chat_id,
                "این بخش هنوز فعال نشده است.\nدر حال تکمیل قابلیت‌ها هستیم ❤️"
            )
        return

    if update.get("type") != "NewMessage":
        return

    message = update.get("new_message", {})
    chat_id = update.get("chat_id")
    sender = message.get("sender_id", "")
    text = (message.get("text") or "").strip()
    message_id = message.get("message_id")

    if not chat_id or not text:
        return

    print("پیام:", text)
    print("شناسه واقعی مدیر:", repr(sender))
    print("شناسه تنظیم‌شده:", repr(BOT_MANAGER))
    print("شناسه پیام:", message_id)

    if text in ("/start", "/panel"):
        if is_manager(sender):
            bot.send_message(
                chat_id,
                f"سلام مدیر عزیز ❤️\nبه {BOT_NAME} خوش آمدی.",
                reply_id=message_id
            )
            main_menu(chat_id)
        else:
            bot.send_message(
                chat_id,
                f"سلام عزیزم ❤️\nبه {BOT_NAME} خوش آمدی.",
                reply_id=message_id
            )

def main():
    print("Connecting to Rubika...")
    print(bot.get_me())
    print("HaMwD Bot Started ❤️")

    while True:
        try:
            for update in bot.get_updates():
                print("داده دریافتی:", update)
                handle_message(update)
            time.sleep(2)
        except KeyboardInterrupt:
            break
        except Exception as e:
            print("ERROR:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
