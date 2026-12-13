import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
BOT_NAME = "HaMwD Bot"
BOT_MANAGER = os.getenv("BOT_MANAGER", "")
API_BASE = "https://botapi.rubika.ir/v3"
DEBUG = True
