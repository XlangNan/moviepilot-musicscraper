# -*- coding: utf-8 -*-
"""
Navidrome(Subsonic API)客户端

只用于:歌单同步(搜索曲目、创建播放列表)、歌手头像(读取歌手列表)。
封面/歌词刮削功能不走这里,是直接扫描文件系统的,和 Navidrome 完全独立。
"""
import hashlib
import os
import secrets
from typing import List, Dict

import requests

DEFAULT_TIMEOUT = 20


def _salt(length: int = 8) -> str:
    return secrets.token_hex(length)[:length]


def _token(password: str, salt: str) -> str:
    return hashlib.md5((password + salt).encode("utf-8")).hexdigest()


def _auth_params(username: str, password: str) -> Dict:
    salt = _salt()
    return {
        "u": username,
        "t": _token(password, salt),
        "s": salt,
        "v": "1.16.1",
        "c": "moviepilot-music-scraper",
        "f": "json",
    }


def _check_ok(result: Dict, action_desc: str):
    if not result or result.get("status") != "ok":
        err = ((result or {}).get("error") or {}).get("message") or "未知错误"
        raise RuntimeError(f"{action_desc}失败: {err}")


def search3(base_url: str, username: str, password: str, query: str, song_count: int = 20) -> List[Dict]:
    url = f"{base_url.rstrip('/')}/rest/search3"
    params = {
        **_auth_params(username, password),
        "query": query,
        "songCount": song_count,
        "artistCount": 0,
        "albumCount": 0,
    }
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    result = (res.json() or {}).get("subsonic-response")
    _check_ok(result, "搜索")
    return (result.get("searchResult3") or {}).get("song") or []


def create_playlist(base_url: str, username: str, password: str, name: str, song_ids: List[str]) -> Dict:
    """走 POST 请求体传参,避免大歌单时 URL 过长导致 414"""
    url = f"{base_url.rstrip('/')}/rest/createPlaylist"
    body = {**_auth_params(username, password), "name": name}
    # requests 的 data 参数对同名多值用列表表示,等效于重复的 query/form 字段
    form_items = list(body.items()) + [("songId", sid) for sid in song_ids]
    res = requests.post(url, data=form_items, timeout=30)
    res.raise_for_status()
    result = (res.json() or {}).get("subsonic-response")
    _check_ok(result, "创建播放列表")
    return result.get("playlist")


def get_artists(base_url: str, username: str, password: str) -> List[Dict]:
    url = f"{base_url.rstrip('/')}/rest/getArtists"
    params = _auth_params(username, password)
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    result = (res.json() or {}).get("subsonic-response")
    _check_ok(result, "获取歌手列表")
    artists = []
    for idx in (result.get("artists") or {}).get("index") or []:
        for a in idx.get("artist") or []:
            artists.append({
                "id": a.get("id"),
                "name": a.get("name"),
                "albumCount": a.get("albumCount", 0),
            })
    return artists
