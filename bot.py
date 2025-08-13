# bot.py
# Telegram bot: Auto-ban from PUBLIC channel when a user leaves the LINKED GROUP
# Environment variables required:
#   - BOT_TOKEN  : Bot token from @BotFather
#   - CHANNEL_ID : numeric id of your public channel (e.g., -1001234567890)
#   - GROUP_ID   : numeric id of the linked discussion group (e.g., -1009876543210)
#
# How it works (no Join Requests needed):
# - Make the bot admin in BOTH the channel (with Ban permission) and the linked group.
# - When someone leaves the GROUP, the bot bans them from the CHANNEL automatically.
#
# python-telegram-bot==21.4

import os
import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, ContextTypes, filters

# ----- Config via environment variables -----
BOT_TOKEN  = os.getenv("BOT_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
GROUP_ID   = int(os.getenv("GROUP_ID", "0"))

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set")
if CHANNEL_ID == 0:
    raise RuntimeError("CHANNEL_ID is not set")
if GROUP_ID == 0:
    raise RuntimeError("GROUP_ID is not set")

# ----- Logging -----
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("crossban")

# ----- Handlers -----
async def on_group_leave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """If a user leaves the linked GROUP, ban them from the CHANNEL."""
    msg = update.message
    # Only handle events from the configured GROUP_ID
    if not msg or msg.chat_id != GROUP_ID or not msg.left_chat_member:
        return

    user = msg.left_chat_member
    uid = user.id

    try:
        await context.bot.ban_chat_member(chat_id=CHANNEL_ID, user_id=uid)
        log.info("Banned user %s from channel %s after leaving group %s", uid, CHANNEL_ID, GROUP_ID)
    except Exception as e:
        log.warning("Ban failed for %s: %s", uid, e)

async def on_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (
        "⚠️ علشان البوت يشتغل:\n"
        "1️⃣ لازم ترفعني مشرف في القناة مع صلاحية الحظر.\n"
        "2️⃣ لازم ترفعني مشرف في مجموعة النقاش المرتبطة بالقناة.\n\n"
        "📌 شغلي: أحظر أي عضو يطلع من مجموعة النقاش مباشرة من القناة."
    )
    await update.message.reply_text(txt)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    # capture leaving events from the linked group only
    app.add_handler(MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, on_group_leave))
    app.add_handler(CommandHandler("start", on_start))

    app.run_polling()

if __name__ == "__main__":
    main()
