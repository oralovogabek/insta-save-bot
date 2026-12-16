import asyncio
import os
import shutil
import uuid
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from database.db import get_language, add_download
from keyboards.inline import media_keyboard
from services.instagram import is_instagram_url, download_media
from config import MAX_FILE_MB

router = Router()
# Temporary in-memory mapping: callback token -> original URL.
AUDIO_JOBS = {}

MESSAGES = {
    "uz": {
        "wait": "⏳ Havola tekshirilmoqda, biroz kuting...",
        "bad": "❌ Instagram havolasini yuboring (Reels yoki post).",
        "fail": "⚠️ Videoni olib bo'lmadi. Havola ochiq ekanini va video mavjudligini tekshiring. Instagram ayrim kontentlarni yuklashga ruxsat bermasligi mumkin.",
        "large": "⚠️ Fayl Telegram orqali yuborish uchun juda katta.",
        "audio_wait": "🎵 Audio tayyorlanmoqda...",
        "audio_fail": "⚠️ Audioni ajratib bo'lmadi. Videoda audio bo'lmasligi yoki manba cheklangan bo'lishi mumkin.",
        "done": "✅ Tayyor! Quyidagi tugma orqali audioni olishingiz mumkin."
    },
    "ru": {
        "wait": "⏳ Проверяю ссылку, подождите...",
        "bad": "❌ Отправьте ссылку Instagram (Reels или публикация).",
        "fail": "⚠️ Не удалось получить видео. Проверьте, что ссылка открыта и видео доступно. Instagram может ограничивать загрузку некоторых материалов.",
        "large": "⚠️ Файл слишком большой для отправки через Telegram.",
        "audio_wait": "🎵 Подготавливаю аудио...",
        "audio_fail": "⚠️ Не удалось извлечь аудио. Возможно, в видео нет звука или источник ограничен.",
        "done": "✅ Готово! Используйте кнопку ниже, чтобы получить аудио."
    },
    "en": {
        "wait": "⏳ Checking the link, please wait...",
        "bad": "❌ Send an Instagram link (Reels or post).",
        "fail": "⚠️ Could not fetch the video. Check that the link is public and available. Instagram may restrict some content.",
        "large": "⚠️ The file is too large to send through Telegram.",
        "audio_wait": "🎵 Preparing audio...",
        "audio_fail": "⚠️ Could not extract audio. The video may have no audio or the source may be restricted.",
        "done": "✅ Done! Use the button below to get the audio."
    }
}

async def safe_cleanup(path):
    if path:
        await asyncio.to_thread(shutil.rmtree, path, True)

@router.message(F.text)
async def handle_link(message: Message):
    url = message.text.strip()
    if not is_instagram_url(url):
        return
    lang = await get_language(message.from_user.id)
    t = MESSAGES.get(lang, MESSAGES["uz"])
    status = await message.answer(t["wait"])
    folder = None
    try:
        file_path, folder = await download_media(url, audio=False)
        if os.path.getsize(file_path) > MAX_FILE_MB * 1024 * 1024:
            await status.edit_text(t["large"])
            return
        token = uuid.uuid4().hex[:12]
        AUDIO_JOBS[token] = (url, lang)
        await message.answer_video(
            FSInputFile(file_path),
            caption=t["done"],
            reply_markup=media_keyboard(token, lang),
            supports_streaming=True
        )
        await add_download(message.from_user.id, "video")
        await status.delete()
    except Exception:
        await status.edit_text(t["fail"])
    finally:
        await safe_cleanup(folder)

@router.callback_query(F.data.startswith("audio:"))
async def send_audio(callback: CallbackQuery):
    token = callback.data.split(":", 1)[1]
    job = AUDIO_JOBS.get(token)
    if not job:
        await callback.answer("Bu tugma eskirgan. Havolani qayta yuboring.", show_alert=True)
        return
    url, lang = job
    t = MESSAGES.get(lang, MESSAGES["uz"])
    await callback.answer()
    status = await callback.message.answer(t["audio_wait"])
    folder = None
    try:
        file_path, folder = await download_media(url, audio=True)
        if os.path.getsize(file_path) > MAX_FILE_MB * 1024 * 1024:
            await status.edit_text(t["large"])
            return
        await callback.message.answer_audio(FSInputFile(file_path), title="Instagram audio", performer="Izlaydi Bot")
        await add_download(callback.from_user.id, "audio")
        await status.delete()
    except Exception:
        await status.edit_text(t["audio_fail"])
    finally:
        await safe_cleanup(folder)
