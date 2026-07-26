# -*- coding: utf-8 -*-
"""
匹配逻辑:与 Node 版本保持同样的规则,方便理解和对照
- 精确匹配:歌名与艺人名归一化后完全一致
- 模糊匹配:歌名相似度 * 0.7 + 艺人相似度 * 0.3,>= 0.8 视为匹配
"""
import re
from difflib import SequenceMatcher
from typing import List, Dict, Optional

_BRACKET_RE = re.compile(r"[\(（].*?[\)）]|[\[【].*?[\]】]")
_NON_WORD_RE = re.compile(r"[^\w]", re.UNICODE)


def normalize(text: Optional[str]) -> str:
    if not text:
        return ""
    text = _BRACKET_RE.sub("", str(text))
    text = _NON_WORD_RE.sub("", text)
    return text.lower().strip()


def similarity(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()


def find_best_song_match(target_title: str, target_artist: str, candidates: List[Dict]):
    """
    candidates: 每个候选形如 {name, artists: [...]}
    返回 (candidate, score, method) 或 None
    """
    target_title_n = normalize(target_title)
    target_artist_n = normalize(target_artist or "")

    best = None
    best_score = 0.0

    for c in candidates:
        c_title_n = normalize(c.get("name"))
        c_artist_n = normalize((c.get("artists") or [""])[0] if c.get("artists") else "")

        if c_title_n == target_title_n and (target_artist_n == "" or c_artist_n == target_artist_n):
            return c, 1.0, "exact"

        title_score = similarity(c_title_n, target_title_n)
        artist_score = similarity(c_artist_n, target_artist_n) if target_artist_n else 1.0
        combined = title_score * 0.7 + artist_score * 0.3

        if combined > best_score:
            best_score = combined
            best = c

    if best is not None and best_score >= 0.8:
        return best, best_score, "fuzzy"
    return None
