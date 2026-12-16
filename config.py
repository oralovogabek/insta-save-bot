
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram bot tokeni
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

# Admin Telegram ID
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# Yuklab olish sozlamalari
MAX_FILE_MB = 45
DOWNLOAD_TIMEOUT = 180

# Vaqtinchalik fayllarni saqlash
TEMP_DIR = "downloads"

# Audio sifati
AUDIO_BITRATE = "192k"

# Qo'llab-quvvatlanadigan tillar
LANGUAGES = ["uz", "ru", "en"]

# Bot nomi
BOT_NAME = "Insta save bot"

if not BOT_TOKEN:
    raise ValueError(
        "BOT_TOKEN topilmadi! .env fayliga bot tokenini yozing."
    )

os.makedirs(TEMP_DIR, exist_ok=True)
