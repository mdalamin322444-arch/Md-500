# Master AI Bot — নতুন Telegram AI Bot

এটি সম্পূর্ণ আলাদা Telegram AI bot project। পুরোনো কোনো বটের কোড বা ফাইলের ওপর নির্ভর করে না।

## কী কী আছে
- Telegram-এ AI-এর সঙ্গে সাধারণ কথোপকথন।
- `/settings` মেনুতে সব কাস্টমাইজেশন।
- AI-এর নাম, পরিচয়, ব্যক্তিত্ব, উত্তর দেওয়ার ধরন, ভাষা ও অতিরিক্ত নির্দেশনা পরিবর্তন।
- চ্যাটে স্বাভাবিক ভাষায় সেটিংস বদলানো: যেমন “আজ থেকে তোমার নাম মাস্টার জন”।
- বানান/কথ্য ভাষার ভিন্নতা বোঝার চেষ্টা; নির্দেশ অস্পষ্ট হলে প্রশ্ন করে।
- SQLite-এ সেটিংস সংরক্ষণ; রিস্টার্টের পরও থাকে।
- ঐচ্ছিক চ্যাট মেমোরি চালু/বন্ধ ও মুছে ফেলা।
- Docker ও worker deployment ফাইল।

## প্রয়োজনীয় API
1. Telegram bot token: Telegram-এর `@BotFather` থেকে।
2. Gemini API key: Google AI Studio থেকে। Gemini API-এর ব্যবহার/কোটা Google-এর বর্তমান শর্ত অনুযায়ী; সব ব্যবহারের জন্য বিনামূল্যের নিশ্চয়তা নেই।

## GitHub-এ আপলোড
1. ZIP extract করো।
2. ভেতরের সব ফাইল GitHub repository-র root-এ upload করো।
3. Hosting service-এ repository connect করো।
4. Environment Variables-এ `BOT_TOKEN` এবং `GEMINI_API_KEY` যোগ করো।
5. Start command: `python main.py` (worker/background service হিসেবে চালাবে)।
6. Deploy করো।

## Environment variables
`.env.example` ফাইল দেখে মানগুলো যোগ করো:
- `BOT_TOKEN` — আবশ্যক
- `GEMINI_API_KEY` — আবশ্যক
- `GEMINI_MODEL` — ডিফল্ট `gemini-2.5-flash`
- `DATABASE_PATH` — ডিফল্ট `data/bot.sqlite3`

লোকাল চালাতে:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env-এ key বসাও
python main.py
```

Windows হলে virtual environment activate করার কমান্ড আলাদা হতে পারে।

## Telegram ব্যবহার
- `/start` — শুরু
- `/settings` — সব সেটিংস
- `/help` — সাহায্য
- `/cancel` — সেটিংস সম্পাদনা বাতিল

Settings menu থেকেই সব সেটিংস দেখা ও বদলানো যাবে।

## গুরুত্বপূর্ণ
- API key কখনো GitHub-এ commit করবে না। Hosting-এর Environment Variables-এ রাখবে।
- Free hosting সবসময় ২৪/৭ চালু থাকার নিশ্চয়তা দেয় না; hosting provider-এর বর্তমান plan/limits দেখে নেবে।
- ডাটাবেস ফাইল স্থায়ী storage-এ রাখতে হবে। Hosting-এ ephemeral filesystem হলে persistent disk/volume configure করো, নইলে redeploy-এ SQLite ডেটা হারাতে পারে।
- এই project polling mode-এ চলে; একই bot token দিয়ে একসঙ্গে একাধিক instance চালাবে না।
