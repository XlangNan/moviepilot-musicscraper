# -*- coding: utf-8 -*-
"""
网易云 API 客户端

依赖一个自建的 NeteaseCloudMusicApi 代理服务(https://github.com/Binaryify/NeteaseCloudMusicApi),
本模块只是对它的接口做简单封装,不直接跟网易云官方交互。
"""
import time
from typing import List, Dict, Optional, Tuple

import requests

DEFAULT_TIMEOUT = 15


def _ts() -> int:
    return int(time.time() * 1000)


def get_user_playlists(base: str, uid: str, cookie: str = "") -> List[Dict]:
    """获取某个 UID 下的歌单列表(公开歌单不需要 cookie)"""
    url = f"{base.rstrip('/')}/user/playlist"
    params = {"uid": uid, "limit": 1000, "timestamp": _ts()}
    if cookie:
        params["cookie"] = cookie
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    data = res.json()
    playlists = data.get("playlist") or []
    result = []
    for p in playlists:
        creator = p.get("creator") or {}
        result.append({
            "id": p.get("id"),
            "name": p.get("name"),
            "trackCount": p.get("trackCount", 0),
            "coverImgUrl": p.get("coverImgUrl", ""),
            "mine": str(creator.get("userId")) == str(uid),
        })
    return result


def get_playlist_tracks(base: str, playlist_id, cookie: str = "") -> Tuple[str, List[Dict]]:
    """获取歌单里所有歌曲(先拿 trackIds 再分批查详情,避免大歌单只返回部分曲目)"""
    detail_url = f"{base.rstrip('/')}/playlist/detail"
    params = {"id": playlist_id, "timestamp": _ts()}
    if cookie:
        params["cookie"] = cookie
    res = requests.get(detail_url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    data = res.json()
    playlist = data.get("playlist")
    if not playlist:
        raise RuntimeError("获取歌单详情失败,请检查歌单 ID 或 API 地址")

    playlist_name = playlist.get("name") or f"歌单_{playlist_id}"
    track_ids = [t["id"] for t in (playlist.get("trackIds") or [])]

    if not track_ids:
        return playlist_name, []

    all_tracks = []
    detail_url = f"{base.rstrip('/')}/song/detail"
    for i in range(0, len(track_ids), 200):
        batch = track_ids[i:i + 200]
        params = {"ids": ",".join(str(x) for x in batch), "timestamp": _ts()}
        if cookie:
            params["cookie"] = cookie
        res = requests.get(detail_url, params=params, timeout=DEFAULT_TIMEOUT)
        res.raise_for_status()
        songs = res.json().get("songs") or []
        for s in songs:
            all_tracks.append({
                "id": s.get("id"),
                "name": s.get("name"),
                "artists": [a.get("name") for a in (s.get("ar") or [])],
                "album": (s.get("al") or {}).get("name", ""),
                "duration": s.get("dt", 0),
            })

    return playlist_name, all_tracks


def search_artist(base: str, name: str, limit: int = 8) -> List[Dict]:
    """搜索歌手,用于歌手头像功能"""
    url = f"{base.rstrip('/')}/search"
    params = {"keywords": name, "type": 100, "limit": limit, "timestamp": _ts()}
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    artists = ((res.json().get("result") or {}).get("artists")) or []
    return [
        {"id": a.get("id"), "name": a.get("name"), "imageUrl": a.get("img1v1Url") or a.get("picUrl") or ""}
        for a in artists
    ]


def search_song(base: str, keyword: str, limit: int = 8) -> List[Dict]:
    """搜索歌曲,用于封面/歌词刮削的匹配"""
    url = f"{base.rstrip('/')}/search"
    params = {"keywords": keyword, "type": 1, "limit": limit, "timestamp": _ts()}
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    songs = ((res.json().get("result") or {}).get("songs")) or []
    result = []
    for s in songs:
        album = s.get("album") or s.get("al") or {}
        artists = s.get("artists") or s.get("ar") or []
        result.append({
            "source": "netease",
            "id": s.get("id"),
            "name": s.get("name"),
            "artists": [a.get("name") for a in artists],
            "album": album.get("name", ""),
            "picUrl": album.get("picUrl", ""),
        })
    return result


def get_song_detail(base: str, song_id) -> Optional[Dict]:
    """歌曲详情,主要用来补搜索结果里缺失的封面图"""
    url = f"{base.rstrip('/')}/song/detail"
    params = {"ids": song_id, "timestamp": _ts()}
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    songs = res.json().get("songs") or []
    if not songs:
        return None
    s = songs[0]
    al = s.get("al") or {}
    return {
        "id": s.get("id"),
        "name": s.get("name"),
        "artists": [a.get("name") for a in (s.get("ar") or [])],
        "album": al.get("name", ""),
        "picUrl": al.get("picUrl", ""),
    }


def get_lyric(base: str, song_id) -> Optional[str]:
    """获取歌词(优先用逐字/逐行时间戳版本)"""
    url = f"{base.rstrip('/')}/lyric"
    params = {"id": song_id, "timestamp": _ts()}
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    lrc = (res.json().get("lrc") or {}).get("lyric")
    return lrc or None
