import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import ContextTypes
from .db import get_settings, save_settings, add_history, clear_history, DEFAULTS
from .ai import understand_and_reply
from .ui import settings_keyboard, settings_text

log = logging.getLogger(__name__)
FIELDS = {
    "name": ("AI-এর নাম", "তোমার AI-এর নতুন নাম লিখে পাঠাও।"),
    "identity": ("পরিচয়", "AI-এর পরিচয় কী হবে, লিখে পাঠাও।"),
    "personality": ("ব্যক্তিত্ব", "AI কেমন আচরণ করবে, লিখে পাঠাও।"),
    "style": ("উত্তরের ধরন", "কীভাবে উত্তর দেবে, লিখে পাঠাও।"),
    "language": ("ভাষা", "কোন ভাষায় উত্তর দেবে, লিখে পাঠাও।"),
    "custom": ("অতিরিক্ত নির্দেশনা", "স্থায়ী অতিরিক্ত নির্দেশনা লিখে পাঠাও।"),
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = get_settings(update.effective_user.id)
    await update.message.reply_text(
        f"স্বাগতম! আমি {s['name']}।\n\nআমার সঙ্গে স্বাভাবিক ভাষায় কথা বলো। "
        "আমার নাম বা আচরণ বদলাতে /settings চাপো।",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⚙️ Settings খুলুন", callback_data="s:home")]])
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ব্যবহার:\n/start — শুরু\n/settings — সব সেটিংস\n/cancel — চলমান সেটিংস সম্পাদনা বাতিল\n\n"
        "উদাহরণ: “আজ থেকে তোমার নাম মাস্টার জন” বা “এখন থেকে সংক্ষেপে উত্তর দেবে।”"
    )

async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = get_settings(update.effective_user.id)
    await update.message.reply_text(settings_text(s), parse_mode=ParseMode.MARKDOWN,
                                    reply_markup=settings_keyboard())

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("setting_field", None)
    await update.message.reply_text("চলমান সেটিংস সম্পাদনা বাতিল করা হয়েছে। /settings")

async def settings_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    action = q.data.split(":", 1)[1]
    uid = q.from_user.id
    s = get_settings(uid)
    if action == "home":
        await q.edit_message_text(settings_text(s), parse_mode=ParseMode.MARKDOWN,
                                  reply_markup=settings_keyboard())
    elif action in FIELDS:
        context.user_data["setting_field"] = action
        title, prompt = FIELDS[action]
        await q.message.reply_text(f"✏️ {title}\n{prompt}\n\nবাতিল করতে /cancel লিখো।")
    elif action == "view":
        await q.message.reply_text(settings_text(s), parse_mode=ParseMode.MARKDOWN,
                                   reply_markup=settings_keyboard())
    elif action == "memory":
        s["history_enabled"] = not s["history_enabled"]
        save_settings(uid, s)
        if not s["history_enabled"]:
            clear_history(uid)
        await q.message.reply_text(
            f"চ্যাট মেমোরি এখন {'চালু' if s['history_enabled'] else 'বন্ধ'}।",
            reply_markup=settings_keyboard()
        )
    elif action == "reset":
        context.user_data["confirm_reset"] = True
        await q.message.reply_text(
            "সব কাস্টম সেটিংস ডিফল্টে ফিরিয়ে দেব? নিশ্চিত হলে নিচে চাপো।",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("হ্যাঁ, রিসেট", callback_data="s:reset_yes"),
                 InlineKeyboardButton("না", callback_data="s:reset_no")]
            ])
        )
    elif action == "reset_yes":
        save_settings(uid, DEFAULTS.copy())
        clear_history(uid)
        context.user_data.pop("confirm_reset", None)
        await q.message.reply_text("সব সেটিংস ডিফল্টে ফিরেছে।", reply_markup=settings_keyboard())
    elif action == "reset_no":
        context.user_data.pop("confirm_reset", None)
        await q.message.reply_text("রিসেট বাতিল হয়েছে।", reply_markup=settings_keyboard())
    elif action == "help":
        await q.message.reply_text(
            "এই মেনু থেকে নাম, পরিচয়, ব্যক্তিত্ব, উত্তরের ধরন, ভাষা ও অতিরিক্ত নির্দেশনা বদলাতে পারবে। "
            "চ্যাটে স্বাভাবিক ভাষায় বলেও সেটিংস বদলানো যায়। অস্পষ্ট নির্দেশে বট আগে প্রশ্ন করবে।",
            reply_markup=settings_keyboard()
        )

async def text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    message = (update.message.text or "").strip()
    if not message:
        return
    field = context.user_data.pop("setting_field", None)
    if field:
        if len(message) > 1200:
            await update.message.reply_text("লেখাটি বেশি বড়। ১২০০ অক্ষরের মধ্যে পাঠাও।")
            context.user_data["setting_field"] = field
            return
        s = get_settings(uid)
        s[field] = message
        save_settings(uid, s)
        await update.message.reply_text(f"✅ {FIELDS[field][0]} আপডেট হয়েছে: {message}\n\n/settings")
        return

    s = get_settings(uid)
    result = await understand_and_reply(uid, message, s)
    kind = result.get("type")
    if kind == "update":
        field = result.get("field")
        value = str(result.get("value", "")).strip()
        confidence = float(result.get("confidence", 0))
        if field not in FIELDS or not value or len(value) > 1200 or confidence < 0.78 or result.get("ask_confirmation"):
            question = result.get("message") or "কোন সেটিংসটি কীভাবে পরিবর্তন করতে চাও, একটু পরিষ্কার করে বলবে?"
            await update.message.reply_text(question)
            return
        s[field] = value
        save_settings(uid, s)
        await update.message.reply_text(f"✅ {FIELDS[field][0]} পরিবর্তন করেছি: {value}\n\nআরও পরিবর্তন করতে /settings")
        add_history(uid, "user", message)
        add_history(uid, "model", f"সেটিংস আপডেট: {field} = {value}")
    elif kind == "clarify":
        await update.message.reply_text(result.get("question", "কোন সেটিংসটি বদলাতে চাও, একটু পরিষ্কার করে বলো।"))
    elif kind == "reply":
        answer = result.get("text", "").strip() or "দুঃখিত, উত্তর তৈরি করতে পারিনি।"
        add_history(uid, "user", message)
        add_history(uid, "model", answer)
        await update.message.reply_text(answer)
    else:
        await update.message.reply_text(result.get("text", "AI সেবা এখন পাওয়া যাচ্ছে না।"))
