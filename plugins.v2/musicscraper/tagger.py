# -*- coding: utf-8 -*-
"""
音频文件标签读写,用 mutagen 做,覆盖 mp3 / flac / m4a(mp4) / ogg 这几种常见格式。
Node 版本用的是 node-taglib-sharp,这里换成 Python 生态里最通用的 mutagen。
"""
import base64
import os
from pathlib import Path
from typing import Dict, Optional

from mutagen import File as MutagenFile
from mutagen.id3 import ID3, APIC, ID3NoHeaderError
from mutagen.flac import FLAC, Picture
from mutagen.mp4 import MP4, MP4Cover
from mutagen.oggvorbis import OggVorbis
from mutagen.oggopus import OggOpus

AUDIO_EXTENSIONS = {".mp3", ".flac", ".m4a", ".mp4", ".ogg", ".oga", ".opus"}


def guess_from_filename(path: str) -> Dict[str, str]:
    """标签缺失时的兜底:按常见的 "歌手 - 歌名.ext" 命名猜"""
    base = Path(path).stem
    parts = base.split(" - ")
    if len(parts) >= 2:
        return {"artist": parts[0].strip(), "title": " - ".join(parts[1:]).strip()}
    return {"artist": "", "title": base.strip()}


def read_tags(path: str) -> Dict[str, str]:
    """用 EasyID3/易用接口读取标题、歌手、专辑,读不到就从文件名猜"""
    title, artist, album = "", "", ""
    try:
        audio = MutagenFile(path, easy=True)
        if audio is not None:
            title = (audio.get("title") or [""])[0]
            artist = (audio.get("artist") or [""])[0]
            album = (audio.get("album") or [""])[0]
    except Exception:
        pass

    if not title:
        guessed = guess_from_filename(path)
        title = guessed["title"]
        if not artist:
            artist = guessed["artist"]

    return {"title": title, "artist": artist, "album": album}


def has_cover(path: str) -> bool:
    ext = Path(path).suffix.lower()
    try:
        if ext == ".mp3":
            try:
                tags = ID3(path)
            except ID3NoHeaderError:
                return False
            return len(tags.getall("APIC")) > 0
        if ext == ".flac":
            audio = FLAC(path)
            return len(audio.pictures) > 0
        if ext in (".m4a", ".mp4"):
            audio = MP4(path)
            return bool(audio.tags and audio.tags.get("covr"))
        if ext in (".ogg", ".oga"):
            audio = OggVorbis(path)
            return "metadata_block_picture" in audio
        if ext == ".opus":
            audio = OggOpus(path)
            return "metadata_block_picture" in audio
    except Exception:
        return False
    return False


def embed_cover(path: str, image_bytes: bytes, mime: str = "image/jpeg") -> None:
    """把封面图嵌入到音频文件里,按格式分别处理"""
    ext = Path(path).suffix.lower()

    if ext == ".mp3":
        try:
            tags = ID3(path)
        except ID3NoHeaderError:
            tags = ID3()
        # 先清掉已有封面,避免重复堆积
        tags.delall("APIC")
        tags.add(APIC(encoding=3, mime=mime, type=3, desc="cover", data=image_bytes))
        tags.save(path)
        return

    if ext == ".flac":
        audio = FLAC(path)
        audio.clear_pictures()
        pic = Picture()
        pic.data = image_bytes
        pic.type = 3
        pic.mime = mime
        audio.add_picture(pic)
        audio.save()
        return

    if ext in (".m4a", ".mp4"):
        audio = MP4(path)
        cover_format = MP4Cover.FORMAT_PNG if mime == "image/png" else MP4Cover.FORMAT_JPEG
        audio["covr"] = [MP4Cover(image_bytes, imageformat=cover_format)]
        audio.save()
        return

    if ext in (".ogg", ".oga", ".opus"):
        # Vorbis Comments 存图片走 METADATA_BLOCK_PICTURE,内容是 base64 编码的 FLAC Picture 结构
        pic = Picture()
        pic.data = image_bytes
        pic.type = 3
        pic.mime = mime
        pic_data = base64.b64encode(pic.write()).decode("ascii")
        audio = OggOpus(path) if ext == ".opus" else OggVorbis(path)
        audio["metadata_block_picture"] = [pic_data]
        audio.save()
        return

    raise ValueError(f"不支持的音频格式: {ext}")


def write_lyric_file(audio_path: str, lyric_text: str) -> str:
    """歌词存成和歌曲同名的 .lrc,放在同一个目录下"""
    p = Path(audio_path)
    lrc_path = p.with_suffix(".lrc")
    lrc_path.write_text(lyric_text, encoding="utf-8")
    return str(lrc_path)


def lrc_exists(audio_path: str) -> bool:
    return Path(audio_path).with_suffix(".lrc").exists()
