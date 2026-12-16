from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang:uz"),
         InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en")]
    ])

def media_keyboard(token: str, lang: str):
    labels = {
        "uz": ("🎵 Musiqani yuklab olish",),
        "ru": ("🎵 Скачать аудио",),
        "en": ("🎵 Download audio",)
    }
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=labels.get(lang, labels["uz"])[0], callback_data=f"audio:{token}")]
    ])
