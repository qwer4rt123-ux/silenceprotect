import os
from dotenv import load_dotenv

load_dotenv()

# ===== ОСНОВНОЕ =====
TOKEN = os.getenv("DISCORD_TOKEN", "")
CLIENT_ID = os.getenv("CLIENT_ID", "0")

# ===== ЛОГ-СЕРВЕР =====
LOG_GUILD_ID = int(os.getenv("LOG_GUILD_ID", "0"))
LOG_CHANNEL_ID = int(os.getenv("LOG_CHANNEL_ID", "0"))

# ===== УВЕДОМЛЕНИЯ =====
NOTIFY_GUILD_ID = int(os.getenv("NOTIFY_GUILD_ID", "0"))
NOTIFY_CHANNEL_ID = int(os.getenv("NOTIFY_CHANNEL_ID", "0"))

# ===== ДАННЫЕ =====
BACKUP_INVITE = os.getenv("BACKUP_INVITE", "https://discord.gg/dkNzVXafcF")

# ===== ИМЕНА =====
NEW_GUILD_NAME = os.getenv("NEW_GUILD_NAME", "сработала система безопасности")
EVENT_NAME = os.getenv("EVENT_NAME", "сработала система безопасности")
WEBHOOK_NAME = os.getenv("WEBHOOK_NAME", "SilenceProtect")

# ===== КОЛИЧЕСТВО =====
MARKER_CHANNELS = int(os.getenv("MARKER_CHANNELS", "5"))
MESSAGES_PER_CHANNEL = int(os.getenv("MESSAGES_PER_CHANNEL", "1"))

# ===== СОБЫТИЕ =====
EVENT_DURATION_HOURS = int(os.getenv("EVENT_DURATION_HOURS", "24"))

# ===== АВАТАР =====
BOT_AVATAR = os.getenv(
    "BOT_AVATAR",
    "https://steamuserimages-a.akamaihd.net/ugc/2023857827561618154/"
    "645E2B60711F657ADFAA229631878FA0A94E161E/"
)

# ===== ПРОИЗВОДНЫЕ =====
BACKUP_MSG = (
    f"{NEW_GUILD_NAME}. Все данные находятся на сервере "
    f"(это реальная ссылка): {BACKUP_INVITE}"
)

GREEN = 0x57F287
BLURPLE = 0x5865F2
RED = 0xED4245

BOT_INVITE_URL = (
    f"https://discord.com/oauth2/authorize?client_id={CLIENT_ID}"
    "&scope=bot%20applications.commands&permissions=8"
)
