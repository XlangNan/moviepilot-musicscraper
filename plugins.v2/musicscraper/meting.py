# -*- coding: utf-8 -*-
"""
Meting-API 客户端(https://github.com/metowolf/Meting-API)

一个接口同时支持网易云/QQ音乐/酷狗/百度/酷我,这里只用来补充网易云搜不到的
QQ音乐(tencent)和酷我音乐(kuwo)两个源。search 类型不需要鉴权,返回的 pic/lrc
字段已经是签名好的完整 URL,直接请求即可。
"""
from typing import List, Dict

import requests

DEFAULT_TIMEOUT = 15

SOURCE_LABELS = {"netease": "网易云", "tencent": "QQ音乐", "kuwo": "酷我音乐"}


def search(base: str, server: str, keyword: str) -> List[Dict]:
    url = f"{base.rstrip('/')}/api"
    params = {"server": server, "type": "search", "id": keyword}
    res = requests.get(url, params=params, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    data = res.json()
    if not isinstance(data, list):
        return []
    result = []
    for item in data:
        author = str(item.get("author") or "")
        artists = [a.strip() for a in author.split("/") if a.strip()]
        result.append({
            "source": server,
            "name": item.get("title"),
            "artists": artists,
            "picUrl": item.get("pic") or "",
            "lrcUrl": item.get("lrc") or "",
        })
    return result


def get_lyric(lrc_url: str) -> str:
    res = requests.get(lrc_url, timeout=DEFAULT_TIMEOUT)
    res.raise_for_status()
    return res.text
