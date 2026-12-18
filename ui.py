from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from .db import get_settings

def settings_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤖 AI-এর নাম", callback_data="s:name"),
         InlineKeyboardButton("🪪 পরিচয়", callback_data="s:identity")],
        [InlineKeyboardButton("🎭 ব্যক্তিত্ব", callback_data="s:personality"),
         InlineKeyboardButton("✍️ উত্তর দেওয়ার ধরন", callback_data="s:style")],
        [InlineKeyboardButton("🌐 ভাষা", callback_data="s:language"),
         InlineKeyboardButton("🧩 অতিরিক্ত নির্দেশনা", callback_data="s:custom")],
        [InlineKeyboardButton("📋 বর্তমান সেটিংস", callback_data="s:view"),
         InlineKeyboardButton("🧹 চ্যাট মেমোরি", callback_data="s:memory")],
        [InlineKeyboardButton("♻️ সব সেটিংস রিসেট", callback_data="s:reset"),
         InlineKeyboardButton("❔ সাহায্য", callback_data="s:help")],
    ])

def settings_text(settings):
    return (
        "⚙️ **AI Settings**\n\n"
        "সব কাস্টমাইজেশন এই মেনুতেই পাবে। কোনো অপশনে চাপ দিয়ে নতুন মান লিখে পাঠাও।\n\n"
        f"🤖 নাম: {settings['name']}\n"
        f"🪪 পরিচয়: {settings['identity']}\n"
        f"🎭 ব্যক্তিত্ব: {settings['personality']}\n"
        f"✍️ উত্তর: {settings['style']}\n"
        f"🌐 ভাষা: {settings['language']}\n"
        f"🧩 অতিরিক্ত নির্দেশনা: {settings['custom'] or 'নেই'}\n"
        f"🧠 চ্যাট মেমোরি: {'চালু' if settings['history_enabled'] else 'বন্ধ'}"
    )
