import os
import re
import tempfile
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, FSInputFile
from aiogram.filters import CommandStart
from dotenv import load_dotenv
from gtts import gTTS
from googletrans import Translator

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(TOKEN)
dp = Dispatcher()
tr = Translator()

def is_english_text(text: str) -> bool:
    t = text.strip()
    if not t:
        return False
    try:
        return tr.detect(t).lang == "en"
    except:
        return False

@dp.message(CommandStart())
async def start(m: Message):
    await m.answer("English so‘z yoki gap yuboring — men uni o‘zbekchaga tarjima qilib, voice qilib yuboraman.")

@dp.message(F.text)
async def handle_text(m: Message):
    text = (m.text or "").strip()
    if not text:
        return

    if not is_english_text(text):
        await m.answer("Faqat English so‘z/gap yuboring.")
        return

    try:
        uz = tr.translate(text, src="en", dest="uz").text
    except Exception:
        await m.answer("Tarjima qilishda xatolik bo‘ldi. Keyinroq urinib ko‘ring.")
        return

    try:
        tts = gTTS(text=text, lang="en")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
            path = f.name
        tts.save(path)
        await m.answer(f"🇬🇧 {text}\n🇺🇿 {uz}")
        await m.answer_voice(FSInputFile(path))
    except Exception:
        await m.answer(f"🇬🇧 {text}\n🇺🇿 {uz}\n\nVoice yaratishda xatolik bo‘ldi.")
    finally:
        try:
            if 'path' in locals() and os.path.exists(path):
                os.remove(path)
        except Exception:
            pass

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
