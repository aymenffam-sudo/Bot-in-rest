import os
import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# 1. إعداد السجلات (Logging)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# 2. الإعدادات (الثوابت)
KEYAUTH_SELLER_KEY = os.environ.get("KEYAUTH_SELLER_KEY", "")
KEYAUTH_API_URL = "https://keyauth.win/api/seller/"
CHANNEL_URL = "https://t.me/PE_FQ"
SUPPORT_USERNAME = "@PE_FQ"

# 3. دوال القوائم (Keyboards)
def get_main_menu():
    keyboard = [
        [
            InlineKeyboardButton("📁 Get Files", callback_data="get_files"),
            InlineKeyboardButton("🔍 Check Status", callback_data="check_status")
        ],
        [InlineKeyboardButton("🛒 Buy Keys", callback_data="buy_keys")],
        [InlineKeyboardButton("🏦 Account", callback_data="account")],
        [
            InlineKeyboardButton("📞 Support", callback_data="support"),
            InlineKeyboardButton("📢 Channel", url=CHANNEL_URL)
        ],
        [InlineKeyboardButton("ℹ️ About", callback_data="about")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_games_menu():
    keyboard = [
        [InlineKeyboardButton("Free Fire (iOS)", callback_data="game_ff_ios")],
        [InlineKeyboardButton("Gbox (1yr)", callback_data="game_gbox")],
        [InlineKeyboardButton("FF Android (root/no root)", callback_data="game_ff_android")],
        [InlineKeyboardButton("8 ball pool", callback_data="game_8ball")],
        [InlineKeyboardButton("PUBG", callback_data="game_pubg")],
        [InlineKeyboardButton("CODM", callback_data="game_codm")],
        [InlineKeyboardButton("FF (iOS) AIM", callback_data="game_ff_aim")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_back_button(callback_data="back_main"):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data=callback_data)]])

# 4. دوال الأوامر (Command Handlers)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "🛒 <b>Welcome to our store!</b>\n\n"
        "⭐ Best prices guaranteed\n"
        "⭐ Instant delivery\n"
        "⭐ 24/7 Support\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n\n"
        "📦 <b>Choose an option:</b>\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )
    await update.message.reply_text(welcome_text, reply_markup=get_main_menu(), parse_mode="HTML")

async def reset_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ <b>Usage:</b> <code>/reset YOUR_KEY</code>", parse_mode="HTML")
        return
    
    key = context.args[0].upper()
    try:
        params = {"sellerkey": KEYAUTH_SELLER_KEY, "type": "resethwid", "key": key}
        response = requests.get(KEYAUTH_API_URL, params=params, timeout=10)
        data = response.json()
        
        if data.get("success"):
            await update.message.reply_text("♻️ <b>Key has been reset.</b>", parse_mode="HTML")
        else:
            await update.message.reply_text(f"❌ <b>Error:</b> {data.get('message', 'Unknown error')}", parse_mode="HTML")
    except requests.exceptions.Timeout:
        await update.message.reply_text("⏱️ <b>Request timed out. Try again.</b>", parse_mode="HTML")
    except Exception as e:
        logger.error(f"Reset error: {e}")
        await update.message.reply_text("❌ <b>An error occurred.</b>", parse_mode="HTML")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ <b>Usage:</b> <code>/status YOUR_KEY</code>", parse_mode="HTML")
        return
    
    key = context.args[0].upper()
    try:
        params = {"sellerkey": KEYAUTH_SELLER_KEY, "type": "viewkey", "key": key}
        response = requests.get(KEYAUTH_API_URL, params=params, timeout=10)
        data = response.json()
        
        if data.get("success"):
            status_msg = (
                f"🔍 <b>Key Status:</b>\n"
                f"🔑 Key: <code>{data.get('key')}</code>\n"
                f"⏳ Expiry: {data.get('expiry')}\n"
                f"🛡️ Banned: {'Yes' if data.get('banned') else 'No'}"
            )
            await update.message.reply_text(status_msg, parse_mode="HTML")
        else:
            await update.message.reply_text(f"❌ <b>Error:</b> {data.get('message')}", parse_mode="HTML")
    except Exception as e:
        logger.error(f"Status error: {e}")
        await update.message.reply_text("❌ <b>Connection error.</b>", parse_mode="HTML")

# 5. معالج الأزرار (Callback Query Handler)
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "get_files":
        await query.edit_message_text("🎮 <b>Select a game:</b>", reply_markup=get_games_menu(), parse_mode="HTML")
    
    elif query.data == "check_status":
        await query.edit_message_text("🔍 <b>Check Status</b>\n\nUse: <code>/status YOUR_KEY</code>", reply_markup=get_back_button(), parse_mode="HTML")
    
    elif query.data == "buy_keys":
        await query.edit_message_text(f"🛒 <b>Buy Keys</b>\n\nContact: {SUPPORT_USERNAME}", reply_markup=get_back_button(), parse_mode="HTML")
    
    elif query.data == "account":
        user = query.from_user
        await query.edit_message_text(f"🏦 <b>Account</b>\n\n👤 Name: {user.first_name}\n🆔 ID: <code>{user.id}</code>", reply_markup=get_back_button(), parse_mode="HTML")
    
    elif query.data == "support":
        await query.edit_message_text(f"📞 <b>Support</b>\n\nContact: {SUPPORT_USERNAME}", reply_markup=get_back_button(), parse_mode="HTML")
    
    elif query.data == "about":
        await query.edit_message_text("ℹ️ <b>About</b>\n\nPremium cheats & tools.", reply_markup=get_back_button(), parse_mode="HTML")
    
    elif query.data == "back_main":
        await query.edit_message_text("📦 <b>Choose an option:</b>", reply_markup=get_main_menu(), parse_mode="HTML")
    
    elif query.data.startswith("game_"):
        await query.edit_message_text(f"📥 <b>Files</b>\n\nContact {SUPPORT_USERNAME} for access.", reply_markup=get_back_button("get_files"), parse_mode="HTML")

# 6. تشغيل البوت (Main)
def main():
    TOKEN = os.environ.get("8127982822:AAF31IOlyYnUwCpBvZUF160hLDFOmHGutjw", "8622465992:AAGixX_BK57ZI_U-K-iOiclav_QtpCC1zg4")
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("reset", reset_key))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CallbackQueryHandler(button_callback))

    print("✅ Bot is running...")
    application.run_polling()

if __name__ == "__main__":
    main()
