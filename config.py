import os

APP_NAME = os.getenv("APP_NAME", "Master AI Bot")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/bot.sqlite3")
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "12"))
