
import asyncio
import os
import shutil
import tempfile
import subprocess

from pathlib import Path
from urllib.parse import urlparse

import yt_dlp


INSTAGRAM_HOSTS = {
    "instagram.com",
    "www.instagram.com",
    "m.instagram.com"
}


def is_instagram_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
        return (
            parsed.scheme in ("http", "https")
            and parsed.hostname in INSTAGRAM_HOSTS
        )
    except Exception:
        return False


def _download_video(url: str):

    folder = tempfile.mkdtemp(prefix="izlaydi_")

    options = {
        "outtmpl": os.path.join(
            folder, "%(id)s.%(ext)s"
        ),

        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,

        "retries": 3,
        "fragment_retries": 3,
        "extractor_retries": 2,
        "socket_timeout": 20,

        # Eng yuqori mavjud sifat
        "format": "best[ext=mp4]/best",

        # Keraksiz formatlarni birlashtirishni kamaytirish
        "merge_output_format": "mp4",

        # Fragmentli media uchun parallel yuklash
        "concurrent_fragment_downloads": 8,

        "restrictfilenames": True,
    }

    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        files = [
            p for p in Path(folder).iterdir()
            if p.is_file()
        ]

        if not files:
            raise RuntimeError("Video topilmadi")

        files.sort(
            key=lambda p: (
                p.suffix.lower() != ".mp4",
                -p.stat().st_size
            )
        )

        return str(files[0]), folder

    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise


def _extract_mp3(video_path: str):

    audio_path = str(
        Path(video_path).with_suffix(".mp3")
    )

    command = [
        "ffmpeg",
        "-y",
        "-i", video_path,
        "-vn",
        "-codec:a", "libmp3lame",
        "-b:a", "192k",
        audio_path
    ]

    result = subprocess.run(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        timeout=180
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr[-500:])

    return audio_path


async def download_video(url: str):

    return await asyncio.to_thread(
        _download_video, url
    )


async def extract_audio(video_path: str):

    return await asyncio.to_thread(
        _extract_mp3, video_path
    )


# Eski kod bilan moslik
async def download_media(url: str, audio: bool = False):

    video_path, folder = await download_video(url)

    if not audio:
        return video_path, folder

    try:
        audio_path = await extract_audio(video_path)
        return audio_path, folder

    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise
