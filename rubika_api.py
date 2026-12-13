import requests
from config import BOT_TOKEN, API_BASE

class RubikaAPI:
    def __init__(self):
        self.base = f"{API_BASE}/{BOT_TOKEN}/"
        self.offset = None
        self.processed = set()

    def request(self, method, data=None):
        try:
            r = requests.post(self.base + method, json=data or {}, timeout=30)
            return r.json()
        except Exception as e:
            print("API ERROR:", e)
            return {}

    def get_me(self):
        return self.request("getMe")

    def get_updates(self):
        data = {"limit": 100}
        if self.offset:
            data["offset_id"] = self.offset

        result = self.request("getUpdates", data)
        print("RAW GETUPDATES:", result)

        if result.get("status") != "OK":
            print("UPDATE ERROR:", result)
            return []

        body = result.get("data", {})
        updates = body.get("updates", [])
        self.offset = body.get("next_offset_id", self.offset)

        fresh = []
        for update in updates:
            msg = update.get("new_message") or update.get("inline_message") or {}
            mid = str(msg.get("message_id", ""))

            if not mid:
                mid = str(msg.get("aux_data", {}).get("button_id", "")) + str(msg.get("sender_id", ""))

            if mid and mid in self.processed:
                continue

            if mid:
                self.processed.add(mid)

            fresh.append(update)

        if len(self.processed) > 2000:
            self.processed.clear()

        return fresh

    def send_message(self, chat_id, text, reply_id=None, keypad=None):
        data = {"chat_id": chat_id, "text": text}
        if reply_id:
            data["reply_to_message_id"] = str(reply_id)
        if keypad:
            data["inline_keypad"] = keypad
        return self.request("sendMessage", data)

    @staticmethod
    def make_keypad(rows):
        return {
            "rows": [
                {
                    "buttons": [
                        {
                            "id": button_id,
                            "type": "Simple",
                            "button_text": label
                        }
                        for label, button_id in row
                    ]
                }
                for row in rows
            ]
        }
