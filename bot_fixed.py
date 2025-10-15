# bot_fixed.py - WITH TOKEN HARDCODED
import os
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler

# ✅ HARDCODE YOUR TOKEN HERE (temporarily for testing)
TOKEN = "8425901355:AAEyc1g748TOycRLiaD6MMwLg7JUVybStY0"  # ← Replace with your actual token

# Or set it directly
# TOKEN = "8425901355:AAEyc1g748TOycRLiaD6MMwLg7JUVybStY0"  # Your actual token

print(f"🔐 Token length: {len(TOKEN) if TOKEN else 'NOT SET'}")

def get_horoscope(sign):
    messages = [
        f"🌟 {sign.upper()} - Today is your day! Positive energy surrounds you.",
        f"✨ {sign.upper()} - Good opportunities coming your way. Stay alert!",
        f"💫 {sign.upper()} - Trust your instincts today. They will guide you right."
    ]
    return random.choice(messages)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("✅ /start command received")
    signs = ["aries", "taurus", "gemini", "cancer", "leo", "virgo", 
             "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"]
    
    keyboard = []
    for i in range(0, 12, 3):
        row = []
        for sign in signs[i:i+3]:
            row.append(InlineKeyboardButton(sign.upper(), callback_data=f"sign_{sign}"))
        keyboard.append(row)
    
    await update.message.reply_text(
        "🔮 *ASTRO BOT* 🔮\n\nChoose your zodiac sign:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("✅ /help command received")
    await update.message.reply_text("Help message working!")

async def test_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("✅ /test command received")
    await update.message.reply_text("✅ Test command working!")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("✅ Button clicked")
    query = update.callback_query
    await query.answer()
    
    if query.data.startswith("sign_"):
        sign = query.data.split("_")[1]
        message = get_horoscope(sign)
        await query.edit_message_text(message)

def main():
    print("🚀 Starting bot...")
    
    if not TOKEN or TOKEN == "YOUR_ACTUAL_BOT_TOKEN_HERE":
        print("❌ ERROR: Token not set! Please replace TOKEN with your actual bot token.")
        return
    
    # Create application
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("test", test_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    print("✅ Bot started successfully!")
    print("📝 Test these commands in Telegram:")
    print("   /start")
    print("   /help") 
    print("   /test")
    
    # Start polling
    application.run_polling()

if __name__ == "__main__":
    main()

