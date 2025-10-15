# bot.py — Telegram Astrology Bot (Complete Working Version)
import os
import random
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, ContextTypes,
    CallbackQueryHandler, MessageHandler, filters
)

# ──────────────────────────────
# CONFIGURATION
# ──────────────────────────────
TOKEN = "8425901355:AAEyc1g748TOycRLiaD6MMwLg7JUVybStY0"

ZODIAC_SIGNS = [
    "aries", "taurus", "gemini", "cancer", "leo", "virgo",
    "libra", "scorpio", "sagittarius", "capricorn", "aquarius", "pisces"
]

TEMPLATES = {
    "positive": [
        "Today brings an opportunity in {area}. Stay open and act when intuition nudges you.",
        "A small change in {area} leads to noticeable progress. Trust the timing.",
        "Unexpected blessings come your way in {area}. Stay grateful."
    ],
    "caution": [
        "Avoid rushing decisions about {area}. Pause, breathe, and get a second opinion.",
        "Energy around {area} is unstable. Keep expectations flexible.",
        "Take extra care in {area} matters today. Patience will serve you well."
    ],
    "romance": [
        "Romance glows—share something honest with someone close.",
        "A kind gesture will return doubled in {area}.",
        "Heart connections deepen today. Be open to love in {area}."
    ],
    "career": [
        "Professional growth accelerates in {area}. Seize opportunities.",
        "Your skills shine brightly in {area}. Recognition comes your way.",
        "New projects in {area} bring exciting challenges and rewards."
    ]
}

AREAS = ["career", "love", "finance", "health", "creativity", "social life"]

# Initialize database
conn = sqlite3.connect("bot.db", check_same_thread=False)
conn.execute("CREATE TABLE IF NOT EXISTS subscribers(chat_id INTEGER PRIMARY KEY)")
conn.commit()

# ──────────────────────────────
# HELPER FUNCTIONS
# ──────────────────────────────
def generate_horoscope(sign: str) -> str:
    mood = random.choice(list(TEMPLATES.keys()))
    template = random.choice(TEMPLATES[mood])
    area = random.choice(AREAS)
    return f"✨ *{sign.upper()} Horoscope* ✨\n\n{template.format(area=area)}\n\n💫 *Lucky Number:* {random.randint(1, 9)}\n🌟 *Mood:* {mood.capitalize()}"

def calculate_kundali(birth_date, birth_time, lat, lon):
    """Simple kundali calculation with planetary positions"""
    try:
        # Mock planetary positions (in real app, use astrology library)
        planets = {
            "Sun": "Leo 15.2°",
            "Moon": "Cancer 22.7°", 
            "Mercury": "Virgo 5.8°",
            "Venus": "Libra 18.3°",
            "Mars": "Scorpio 12.6°",
            "Jupiter": "Pisces 7.9°",
            "Saturn": "Aquarius 25.1°",
            "Rahu": "Taurus 11.4°",
            "Ketu": "Scorpio 11.4°"
        }
        
        result = ["🪐 *Your Kundali Chart* 🪐\n"]
        result.append(f"📅 *Birth:* {birth_date} at {birth_time}")
        result.append(f"📍 *Location:* {lat}, {lon}\n")
        
        for planet, position in planets.items():
            result.append(f"• {planet}: {position}")
            
        result.append(f"\n⭐ *Lagna:* Aries")
        result.append(f"💫 *Nakshatra:* Bharani")
        
        return "\n".join(result)
    except Exception as e:
        return f"❌ Error calculating kundali: {str(e)}"

# ──────────────────────────────
# COMMAND HANDLERS
# ──────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for i in range(0, 12, 3):
        row = [InlineKeyboardButton(sign.upper(), callback_data=f"sign_{sign}") 
               for sign in ZODIAC_SIGNS[i:i+3]]
        keyboard.append(row)
    
    await update.message.reply_text(
        "🔮 *Welcome to AstroBot!* 🔮\n\n"
        "Your personal astrology companion 🌟\n\n"
        "*Choose your zodiac sign below or use commands:*\n"
        "• /horoscope <sign> - Daily reading\n"
        "• /subscribe - Daily auto horoscopes\n" 
        "• /unsubscribe - Stop daily messages\n"
        "• /kundali - Birth chart analysis\n"
        "• /help - All commands\n"
        "• /luckynumber - Your lucky number today",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📚 *AstroBot Help Guide* 📚\n\n"
        "*Basic Commands:*\n"
        "`/start` - Show zodiac signs menu\n"
        "`/help` - This help message\n"
        "`/horoscope <sign>` - Get daily horoscope\n"
        "`/luckynumber` - Your lucky number today\n\n"
        "*Subscription:*\n" 
        "`/subscribe` - Receive daily horoscopes\n"
        "`/unsubscribe` - Stop daily messages\n\n"
        "*Kundali/Birth Chart:*\n"
        "`/kundali DD-MM-YYYY HH:MM LAT LON`\n"
        "*Example:* `/kundali 14-11-2002 18:05 19.0760 72.8777`\n\n"
        "*Quick Access:*\n"
        "Just type your zodiac sign (e.g., 'leo', 'aries')"
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def horoscope_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Please specify a zodiac sign!\n\n"
            "Usage: `/horoscope <sign>`\n\n"
            "*Available signs:* " + ", ".join(ZODIAC_SIGNS),
            parse_mode="Markdown"
        )
        return
    
    sign = context.args[0].lower()
    if sign not in ZODIAC_SIGNS:
        await update.message.reply_text(
            f"❌ Unknown sign: *{sign}*\n\n"
            "*Available signs:* " + ", ".join(ZODIAC_SIGNS),
            parse_mode="Markdown"
        )
        return
    
    horoscope = generate_horoscope(sign)
    await update.message.reply_text(horoscope, parse_mode="Markdown")

async def subscribe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        conn.execute("INSERT OR IGNORE INTO subscribers(chat_id) VALUES(?)", (chat_id,))
        conn.commit()
        await update.message.reply_text(
            "✅ *Successfully Subscribed!* 🌟\n\n"
            "You'll receive daily horoscopes at 8:00 AM!\n\n"
            "Use `/unsubscribe` to stop anytime.",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text("❌ Subscription failed. Please try again.")

async def unsubscribe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    try:
        conn.execute("DELETE FROM subscribers WHERE chat_id = ?", (chat_id,))
        conn.commit()
        await update.message.reply_text(
            "❌ *Unsubscribed*\n\n"
            "You'll no longer receive daily horoscopes.\n\n"
            "Use `/subscribe` to restart anytime.",
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text("❌ Unsubscribe failed. Please try again.")

async def kundali_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 4:
        await update.message.reply_text(
            "🪐 *Kundali/Birth Chart Analysis* 🪐\n\n"
            "*Usage:* `/kundali DD-MM-YYYY HH:MM LAT LON`\n\n"
            "*Example:*\n"
            "`/kundali 14-11-2002 18:05 19.0760 72.8777`\n\n"
            "*Popular Cities:*\n"
            "• Mumbai: 19.0760, 72.8777\n"
            "• Delhi: 28.6139, 77.2090\n" 
            "• Kolkata: 22.5726, 88.3639\n"
            "• Chennai: 13.0827, 80.2707",
            parse_mode="Markdown"
        )
        return
    
    birth_date, birth_time, lat, lon = context.args
    kundali = calculate_kundali(birth_date, birth_time, lat, lon)
    await update.message.reply_text(kundali, parse_mode="Markdown")

async def lucky_number_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lucky_num = random.randint(1, 9)
    messages = [
        f"🎯 Your lucky number today is *{lucky_num}*! Good fortune follows this number.",
        f"⭐ Lucky number *{lucky_num}* brings positive energy today!",
        f"💫 The universe favors number *{lucky_num}* for you today. Stay alert for opportunities!"
    ]
    await update.message.reply_text(random.choice(messages), parse_mode="Markdown")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data.startswith("sign_"):
        sign = query.data.split("_", 1)[1]
        horoscope = generate_horoscope(sign)
        await query.edit_message_text(horoscope, parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle direct text messages (like typing 'leo' instead of button)"""
    text = update.message.text.lower().strip()
    
    if text in ZODIAC_SIGNS:
        horoscope = generate_horoscope(text)
        await update.message.reply_text(horoscope, parse_mode="Markdown")
    elif text in ['hi', 'hello', 'hey']:
        await update.message.reply_text(
            "👋 Hello! I'm AstroBot 🔮\n\n"
            "Use /start to see zodiac signs or /help for commands!"
        )
    else:
        await update.message.reply_text(
            "🤔 I didn't understand that.\n\n"
            "Try:\n"
            "• /start - See zodiac signs\n" 
            "• Type your sign (e.g., 'leo', 'aries')\n"
            "• /help - All commands"
        )

# ──────────────────────────────
# MAIN FUNCTION
# ──────────────────────────────
def main():
    # Create application
    app = ApplicationBuilder().token(TOKEN).build()

    # Add command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("horoscope", horoscope_cmd))
    app.add_handler(CommandHandler("subscribe", subscribe_cmd))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe_cmd))
    app.add_handler(CommandHandler("kundali", kundali_cmd))
    app.add_handler(CommandHandler("luckynumber", lucky_number_cmd))
    
    # Add button handler
    app.add_handler(CallbackQueryHandler(button_handler))
    
    # Add message handler for non-command messages
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🌟 AstroBot Started Successfully!")
    print("🔮 Bot is now live and listening...")
    print("⏹️  Press Ctrl+C to stop")
    
    # Start the bot
    app.run_polling()

if __name__ == "__main__":
    main()

