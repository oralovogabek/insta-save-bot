from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from config import ADMIN_ID
from database.db import get_stats

router = Router()

@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not ADMIN_ID or message.from_user.id != ADMIN_ID:
        return
    users, total, videos, audios = await get_stats()
    await message.answer(
        "<b>🛠 ADMIN PANEL</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{users}</b>\n"
        f"📥 Jami yuklashlar: <b>{total}</b>\n"
        f"🎬 Videolar: <b>{videos}</b>\n"
        f"🎵 Audio: <b>{audios}</b>"
    )
