import asyncio
from telegram import Bot

TOKEN = "8425901355:AAEyc1g748TOycRLiaD6MMwLg7JUVybStY0"  # ← Replace with your actual token

async def test_token():
    bot = Bot(TOKEN)
    try:
        me = await bot.get_me()
        print(f"✅ Token valid! Bot: @{me.username}")
        print(f"✅ Bot name: {me.first_name}")
        return True
    except Exception as e:
        print(f"❌ Token invalid: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_token())

