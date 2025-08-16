# queue_phone_bot_v2.py
import json
import os
import threading
from typing import List

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# ====== CONFIG ======
BOT_TOKEN = "8339471188:AAFP2Ojdytsfsy_BAULwHBC0kzlYqkjDHtM" # BotFather token
ADMINS = [7209334413] # তোমার Telegram user_id এখানে রাখো (int)
DATA_FILE = "numbers_queue.json" # নাম্বার স্টোর ফাইল
LOCK = threading.Lock()
# ====================

def load_data() -> dict:
    if not os.path.exists(DATA_FILE):
        return {"queue": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data: dict):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_admin(user_id: int) -> bool:
    return user_id in ADMINS

def parse_bulk_input(raw: str) -> List[str]:
    for sep in ["\r\n", "\n", ";"]:
        raw = raw.replace(sep, ",")
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    return parts

# ====== BOT HANDLERS ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (
        "হাই! নম্বর কিউ বট।\n\n"
        "ইউজার কমান্ড:\n"
        "/get বা /claim - পরবর্তী নাম্বার ক্লেইম করবে (আর কাউকে দেখাবে না)\n"
        "/peek - পরবর্তী নাম্বার দেখবে (ক্লেইম করবে না)\n"
        "/remaining - বাকি নাম্বার সংখ্যা\n\n"
        "অ্যাডমিন কমান্ড:\n"
        "/add <number> - একটি নাম্বার যোগ করবে\n"
        "/addbulk <numbers> - একসাথে অনেক নাম্বার যোগ (comma বা newline বিভাজিত)\n"
        "/remove <number> - নাম্বার মুছবে\n"
        "/removeidx <index> - ইনডেক্স (0-based) দিয়ে মুছবে\n"
        "/edit <index> <newnumber> - ইনডেক্স অনুযায়ী নাম্বার বদলাবে\n"
        "/readd <number> - আবার তালিকার শেষে নাম্বার যোগ করবে\n"
        "/list - (অ্যাডমিন) বাকি নাম্বার দেখো\n"
        "/reset - (অ্যাডমিন) সব মুছে ফেলবে\n\n"
        "নোট: ইনডেক্স হতে চাইলে /list চালিয়ে প্রথমে ইনডেক্স দেখো (0 থেকে শুরু)।\n"
        "এটা শুধুই ডেমো/প্রশাসনিক কাজে ব্যবহার করো।"
    )
    await update.message.reply_text(txt)

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id):
        await update.message.reply_text("তোমার অনুমতি নেই।")
        return
    if not context.args:
        await update.message.reply_text("ব্যবহার: /add +88017XXXXXXXX")
        return
    num = " ".join(context.args).strip()
    with LOCK:
        data = load_data()
        if num in data["queue"]:
            await update.message.reply_text("নাম্বারটি আগেই তালিকায় আছে।")
            return
        data["queue"].append(num)
        save_data(data)
    await update.message.reply_text(f"{num} তালিকার শেষে যোগ করা হয়েছে। মোট বাকি: {len(data['queue'])}")

async def addbulk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id):
        await update.message.reply_text("তুমি অ্যাডমিন নও।")
        return
    raw = ""
    if context.args:
        raw = " ".join(context.args)
    else:
        raw = (update.message.text or "").replace("/addbulk", "").strip()
    if not raw:
        await update.message.reply_text("নাম্বারগুলো পাঠাও (comma বা newline দিয়ে আলাদা করে)।")
        return
    new_numbers = parse_bulk_input(raw)
    if not new_numbers:
        await update.message.reply_text("কোনো নাম্বার পাওয়া যায়নি।")
        return
    added = 0
    with LOCK:
        data = load_data()
        for n in new_numbers:
            if n not in data["queue"]:
                data["queue"].append(n)
                added += 1
        save_data(data)
    await update.message.reply_text(f"{added}টি নতুন নাম্বার যোগ হয়েছে। মোট বাকি: {len(data['queue'])}")

# অনুরূপভাবে remove, removeidx, edit, readd, get_number, peek, remaining, list_all, reset ফাংশনগুলোও ঠিকভাবে indent করতে হবে
# তোমার আগের কোডের ফাংশনগুলো দেখলে indent ঠিকভাবে একইভাবে adjust করতে হবে

# ====== MAIN ======
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))

    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("addbulk", addbulk))
    # অন্য handler গুলোও একইভাবে add করতে হবে

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
