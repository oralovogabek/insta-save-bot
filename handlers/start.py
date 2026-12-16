from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from database.db import add_user, set_language, get_language
from keyboards.inline import language_keyboard

router = Router()

TEXTS = {
    "uz": "Assalomu alaykum, <b>{name}</b>! 👋\n\nInstagram havolasini yuboring. Bot ochiq va siz foydalanishga ruxsatli Reels/post videolarini yuklashga urinadi.\n\n🎬 Video yuboriladi, pastidagi tugma orqali undan MP3 audio ajratish mumkin.\n\nTilni o'zgartirish: /language",
    "ru": "Здравствуйте, <b>{name}</b>! 👋\n\nОтправьте ссылку на Instagram. Бот попробует загрузить общедоступное видео, которое вам разрешено использовать.\n\n🎬 Видео будет отправлено с кнопкой для извлечения MP3-аудио.\n\nСменить язык: /language",
    "en": "Hello, <b>{name}</b>! 👋\n\nSend an Instagram link. The bot will try to fetch a public video that you are allowed to use.\n\n🎬 The video will be sent with a button to extract MP3 audio.\n\nChange language: /language"
}

@router.message(CommandStart())
async def start(message: Message):
    user = message.from_user
    await add_user(user.id, user.username, user.first_name)
    lang = await get_language(user.id)
    await message.answer(TEXTS.get(lang, TEXTS["uz"]).format(name=user.first_name or "friend"))

@router.message(Command("language"))
async def language(message: Message):
    await message.answer("Tilni tanlang / Выберите язык / Choose language:", reply_markup=language_keyboard())

@router.callback_query(F.data.startswith("lang:"))
async def set_lang(callback: CallbackQuery):
    lang = callback.data.split(":", 1)[1]
    await set_language(callback.from_user.id, lang)
    await callback.message.edit_text({
        "uz": "🇺🇿 Til o'zbek tiliga o'zgartirildi.",
        "ru": "🇷🇺 Язык изменён на русский.",
        "en": "🇬🇧 Language changed to English."
    }[lang])
    await callback.answer()
