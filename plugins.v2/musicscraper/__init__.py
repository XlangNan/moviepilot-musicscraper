# -*- coding: utf-8 -*-
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from app.plugins import _PluginBase
from app.log import logger

from . import netease, meting, subsonic, matcher, tagger
from .watcher import DebouncedWatcher

SOURCE_LABELS = {"netease": "网易云", "tencent": "QQ音乐", "kuwo": "酷我音乐"}


class MusicScraper(_PluginBase):
    # ------------------------------------------------------------------
    # 插件元信息
    # ------------------------------------------------------------------
    plugin_name = "网易云音乐库工具箱"
    plugin_desc = "歌单同步到 Navidrome、歌手头像下载、封面/歌词刮削(网易云/QQ音乐/酷我音乐)、新文件自动监控刮削。"
    plugin_icon = "Moviepilot_A.png"
    plugin_version = "1.1.0"
    plugin_author = "xlangnan"
    author_url = "https://github.com/xlangnan"
    plugin_config_prefix = "musicscraper_"
    plugin_order = 50
    auth_level = 1

    # ------------------------------------------------------------------
    # 运行时状态
    # ------------------------------------------------------------------
    _enabled = False

    # 配置项(均可在 get_form 里配置)
    _netease_base = ""
    _meting_base = ""
    _netease_uid = ""
    _navidrome_url = ""
    _navidrome_username = ""
    _navidrome_password = ""
    _music_library_dir = ""
    _artist_image_dir = ""
    _watch_enabled = False
    _watch_subdir = ""
    _watch_cover = True
    _watch_lyrics = True

    _watcher: Optional[DebouncedWatcher] = None
    _watch_lock = threading.Lock()

    # ------------------------------------------------------------------
    # MoviePilot 生命周期
    # ------------------------------------------------------------------

    def init_plugin(self, config: dict = None):
        config = config or {}
        self._enabled = bool(config.get("enabled"))
        self._netease_base = config.get("netease_base", "") or ""
        self._meting_base = config.get("meting_base", "") or ""
        self._netease_uid = config.get("netease_uid", "") or ""
        self._navidrome_url = config.get("navidrome_url", "") or ""
        self._navidrome_username = config.get("navidrome_username", "") or ""
        self._navidrome_password = config.get("navidrome_password", "") or ""
        self._music_library_dir = config.get("music_library_dir", "") or ""
        self._artist_image_dir = config.get("artist_image_dir", "") or str(self.get_data_path() / "artist-images")
        self._watch_enabled = bool(config.get("watch_enabled"))
        self._watch_subdir = config.get("watch_subdir", "") or ""
        self._watch_cover = config.get("watch_cover", True)
        self._watch_lyrics = config.get("watch_lyrics", True)

        os.makedirs(self._artist_image_dir, exist_ok=True)

        self._restart_watcher_if_needed()

    def get_state(self) -> bool:
        return self._enabled

    @staticmethod
    def get_render_mode() -> Tuple[str, str]:
        """使用 Vue 联邦组件渲染(而不是默认的 Vuetify JSON 声明式模式)"""
        return "vue", "dist/assets"

    def get_sidebar_nav(self) -> List[Dict[str, Any]]:
        """在主界面左侧导航注册一个独立全页入口,对应 AppPage.vue"""
        return [
            {
                "nav_key": "main",
                "title": "网易云音乐库工具箱",
                "icon": "mdi-music-box-multiple",
                "section": "organize",
                "order": 50,
            }
        ]

    @staticmethod
    def get_command() -> List[Dict[str, Any]]:
        return []

    def get_service(self) -> List[Dict[str, Any]]:
        # 自动监控是常驻线程,不是定时任务,这里不需要注册 cron 服务
        return []

    def stop_service(self):
        self._stop_watcher()

    # ------------------------------------------------------------------
    # 配置表单
    # ------------------------------------------------------------------

    def get_form(self) -> Tuple[List[dict], Dict[str, Any]]:
        form = [
            {
                "component": "VForm",
                "content": [
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {"component": "VSwitch", "props": {"model": "enabled", "label": "启用插件"}}
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {"component": "VSwitch", "props": {"model": "watch_enabled", "label": "启用自动监控新文件"}}
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "netease_base", "label": "网易云 API 代理地址",
                                                   "placeholder": "http://netease-api:3000"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "meting_base", "label": "Meting API 地址(QQ音乐/酷我音乐,可留空)",
                                                   "placeholder": "http://meting-api:80"},
                                    }
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "netease_uid", "label": "你的网易云 UID(用于歌单同步)"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "music_library_dir", "label": "音乐库根目录(容器内路径)",
                                                   "placeholder": "/music"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "watch_subdir", "label": "监控子目录(相对音乐库根目录,留空=全部)"},
                                    }
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "navidrome_url", "label": "Navidrome 地址",
                                                   "placeholder": "https://music.example.com:9443"},
                                    }
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {"component": "VTextField", "props": {"model": "navidrome_username", "label": "Navidrome 用户名"}}
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 4},
                                "content": [
                                    {
                                        "component": "VTextField",
                                        "props": {"model": "navidrome_password", "label": "Navidrome 密码", "type": "password"},
                                    }
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {"component": "VSwitch", "props": {"model": "watch_cover", "label": "自动监控:刮封面"}}
                                ],
                            },
                            {
                                "component": "VCol",
                                "props": {"cols": 12, "md": 6},
                                "content": [
                                    {"component": "VSwitch", "props": {"model": "watch_lyrics", "label": "自动监控:刮歌词"}}
                                ],
                            },
                        ],
                    },
                    {
                        "component": "VRow",
                        "content": [
                            {
                                "component": "VCol",
                                "props": {"cols": 12},
                                "content": [
                                    {
                                        "component": "VAlert",
                                        "props": {
                                            "type": "info",
                                            "variant": "tonal",
                                            "text": (
                                                "歌单同步/歌手头像需要 Navidrome 配置;封面/歌词刮削和自动监控只需要音乐库路径,"
                                                "和 Navidrome 无关。详细用法看插件详情页和 README。"
                                            ),
                                        },
                                    }
                                ],
                            }
                        ],
                    },
                ],
            }
        ]

        default_model = {
            "enabled": False,
            "watch_enabled": False,
            "netease_base": "",
            "meting_base": "",
            "netease_uid": "",
            "music_library_dir": "",
            "watch_subdir": "",
            "navidrome_url": "",
            "navidrome_username": "",
            "navidrome_password": "",
            "watch_cover": True,
            "watch_lyrics": True,
        }
        return form, default_model

    # ------------------------------------------------------------------
    # 详情页:展示监控状态 + 需要人工确认的歌曲列表
    # ------------------------------------------------------------------

    def get_page(self) -> List[dict]:
        watch_status = self.get_data("watch_status") or {}
        need_manual = self.get_data("need_manual") or []

        watching = self._watcher is not None
        status_text = (
            f"监控中,已处理 {watch_status.get('processed', 0)} 个新文件"
            if watching
            else "当前没有在监控"
        )

        rows = []
        for item in need_manual[:100]:
            rows.append({
                "title": item.get("title", ""),
                "artist": item.get("artist", ""),
                "album": item.get("album", ""),
                "reason": item.get("reason", ""),
            })

        page = [
            {
                "component": "VAlert",
                "props": {
                    "type": "success" if watching else "warning",
                    "variant": "tonal",
                    "text": status_text,
                },
            },
        ]

        if rows:
            page.append({
                "component": "VCard",
                "props": {"class": "mt-4"},
                "content": [
                    {"component": "VCardTitle", "props": {"text": "需要人工确认的歌曲"}},
                    {
                        "component": "VTable",
                        "content": [
                            {
                                "component": "thead",
                                "content": [{
                                    "component": "tr",
                                    "content": [
                                        {"component": "th", "text": "歌名"},
                                        {"component": "th", "text": "歌手"},
                                        {"component": "th", "text": "专辑"},
                                        {"component": "th", "text": "原因"},
                                    ],
                                }],
                            },
                            {
                                "component": "tbody",
                                "content": [
                                    {
                                        "component": "tr",
                                        "content": [
                                            {"component": "td", "text": r["title"]},
                                            {"component": "td", "text": r["artist"]},
                                            {"component": "td", "text": r["album"]},
                                            {"component": "td", "text": r["reason"]},
                                        ],
                                    }
                                    for r in rows
                                ],
                            },
                        ],
                    },
                ],
            })
        else:
            page.append({
                "component": "VAlert",
                "props": {"class": "mt-4", "type": "info", "variant": "tonal", "text": "暂时没有需要人工确认的歌曲"},
            })

        page.append({
            "component": "VAlert",
            "props": {
                "class": "mt-4",
                "type": "info",
                "variant": "tonal",
                "text": (
                    "更精细的操作(勾选歌单、搜索歌手头像候选、单曲手动搜索确认封面/歌词)请调用插件 API,"
                    "或者参考插件 README 里列出的接口列表用 HTTP 工具/脚本调用。"
                ),
            },
        })

        return page

    # ------------------------------------------------------------------
    # 插件 API
    # ------------------------------------------------------------------

    def get_api(self) -> List[Dict[str, Any]]:
        return [
            {
                "path": "/playlists",
                "endpoint": self.api_get_playlists,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "获取网易云歌单列表",
            },
            {
                "path": "/sync_playlists",
                "endpoint": self.api_sync_playlists,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "同步选中的歌单到 Navidrome",
            },
            {
                "path": "/artists",
                "endpoint": self.api_get_artists,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "获取 Navidrome 歌手列表",
            },
            {
                "path": "/artist_search",
                "endpoint": self.api_artist_search,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "搜索网易云歌手头像候选",
            },
            {
                "path": "/artist_image_save",
                "endpoint": self.api_artist_image_save,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "下载保存歌手头像",
            },
            {
                "path": "/song_search",
                "endpoint": self.api_song_search,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "搜索歌曲(网易云/QQ音乐/酷我音乐)",
            },
            {
                "path": "/scrape_song",
                "endpoint": self.api_scrape_song,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "手动为某首歌应用封面/歌词",
            },
            {
                "path": "/scan",
                "endpoint": self.api_scan_directory,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "扫描目录并批量刮削封面/歌词",
            },
            {
                "path": "/watch_status",
                "endpoint": self.api_watch_status,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "查询自动监控状态",
            },
        ]

    # --- 歌单同步 -----------------------------------------------------

    def api_get_playlists(self) -> Dict[str, Any]:
        try:
            playlists = netease.get_user_playlists(self._netease_base, self._netease_uid)
            return {"success": True, "playlists": playlists}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def api_sync_playlists(self, playlist_ids: List[str], dry_run: bool = False) -> Dict[str, Any]:
        results = []
        for pid in playlist_ids:
            try:
                name, tracks = netease.get_playlist_tracks(self._netease_base, pid)
                matched_ids = []
                song_results = []
                for track in tracks:
                    try:
                        candidates = subsonic.search3(
                            self._navidrome_url, self._navidrome_username, self._navidrome_password, track["name"]
                        )
                    except Exception as e:
                        song_results.append({"track": track, "status": "error", "message": str(e)})
                        continue

                    norm_candidates = [{"name": c.get("title"), "artists": [c.get("artist")]} for c in candidates]
                    match = matcher.find_best_song_match(
                        track["name"], (track.get("artists") or [""])[0], norm_candidates
                    )
                    if match:
                        idx = norm_candidates.index(match[0])
                        matched_song = candidates[idx]
                        matched_ids.append(matched_song["id"])
                        song_results.append({"track": track, "status": "matched", "method": match[2]})
                    else:
                        song_results.append({"track": track, "status": "unmatched"})

                created = None
                if not dry_run and matched_ids:
                    created = subsonic.create_playlist(
                        self._navidrome_url, self._navidrome_username, self._navidrome_password, name, matched_ids
                    )

                results.append({
                    "playlistId": pid,
                    "playlistName": name,
                    "total": len(tracks),
                    "matchedCount": len(matched_ids),
                    "dryRun": dry_run,
                    "created": bool(created),
                    "results": song_results,
                })
            except Exception as e:
                results.append({"playlistId": pid, "error": str(e)})

        return {"success": True, "playlists": results}

    # --- 歌手头像 -------------------------------------------------------

    def api_get_artists(self) -> Dict[str, Any]:
        try:
            artists = subsonic.get_artists(self._navidrome_url, self._navidrome_username, self._navidrome_password)
            saved = {p.stem for p in Path(self._artist_image_dir).glob("*.jpg")}
            for a in artists:
                a["hasImage"] = a["name"] in saved
            return {"success": True, "artists": artists}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def api_artist_search(self, name: str) -> Dict[str, Any]:
        try:
            candidates = netease.search_artist(self._netease_base, name)
            return {"success": True, "artists": candidates}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def api_artist_image_save(self, artist_name: str, image_url: str) -> Dict[str, Any]:
        import requests

        try:
            res = requests.get(image_url, timeout=20)
            res.raise_for_status()
            safe_name = "".join(c if c not in '/\\:*?"<>|' else "_" for c in artist_name).strip()
            file_path = Path(self._artist_image_dir) / f"{safe_name}.jpg"
            file_path.write_bytes(res.content)
            return {"success": True, "path": str(file_path)}
        except Exception as e:
            return {"success": False, "message": str(e)}

    # --- 封面 / 歌词刮削 -------------------------------------------------

    def _search_all_sources(self, title: str, artist: str) -> Optional[Tuple[Dict, str]]:
        """依次尝试网易云 -> QQ音乐 -> 酷我音乐,只要精确匹配就用"""
        keyword = f"{title} {artist}".strip()

        attempts = [("netease", lambda: netease.search_song(self._netease_base, keyword))]
        if self._meting_base:
            attempts.append(("tencent", lambda: meting.search(self._meting_base, "tencent", keyword)))
            attempts.append(("kuwo", lambda: meting.search(self._meting_base, "kuwo", keyword)))

        best_fallback = None
        tried = []
        for source_name, search_fn in attempts:
            try:
                candidates = search_fn()
            except Exception as e:
                tried.append(f"{SOURCE_LABELS[source_name]}(请求失败: {e})")
                continue

            match = matcher.find_best_song_match(title, artist, candidates)
            if match and match[2] == "exact":
                return match[0], None
            if match and (best_fallback is None or match[1] > best_fallback[1]):
                best_fallback = match
            tried.append(SOURCE_LABELS[source_name])

        if best_fallback:
            c = best_fallback[0]
            reason = (
                f"{'/'.join(tried)}都没有精确匹配,最佳候选({SOURCE_LABELS.get(c.get('source'), c.get('source'))}):"
                f"{c.get('name')} - {'/'.join(c.get('artists') or [])}"
            )
        else:
            reason = f"{'/'.join(tried)}都没搜到匹配的歌曲"
        return None, reason

    def _fetch_cover_url(self, candidate: Dict) -> Optional[str]:
        if candidate.get("source") == "netease":
            if candidate.get("picUrl"):
                return candidate["picUrl"]
            detail = netease.get_song_detail(self._netease_base, candidate["id"])
            return detail.get("picUrl") if detail else None
        return candidate.get("picUrl")

    def _fetch_lyric(self, candidate: Dict) -> Optional[str]:
        if candidate.get("source") == "netease":
            return netease.get_lyric(self._netease_base, candidate["id"])
        if candidate.get("lrcUrl"):
            return meting.get_lyric(candidate["lrcUrl"])
        return None

    def _scrape_one_file(self, path: str, do_cover: bool, do_lyrics: bool, overwrite: bool = False) -> Dict[str, Any]:
        import requests

        tags = tagger.read_tags(path)
        title, artist = tags["title"], tags["artist"]

        need_cover = do_cover and (overwrite or not tagger.has_cover(path))
        need_lyric = do_lyrics and (overwrite or not tagger.lrc_exists(path))

        if not need_cover and not need_lyric:
            return {"status": "skipped", "title": title, "artist": artist}

        candidate, reason = self._search_all_sources(title, artist)
        if not candidate:
            return {"status": "needManual", "title": title, "artist": artist, "album": tags["album"],
                     "path": path, "reason": reason}

        errors = []
        cover_done = lyric_done = False

        if need_cover:
            try:
                pic_url = self._fetch_cover_url(candidate)
                if pic_url:
                    img_res = requests.get(pic_url, timeout=20)
                    img_res.raise_for_status()
                    tagger.embed_cover(path, img_res.content, "image/jpeg")
                    cover_done = True
                else:
                    errors.append("没有找到封面图")
            except Exception as e:
                errors.append(f"封面处理失败: {e}")

        if need_lyric:
            try:
                lrc = self._fetch_lyric(candidate)
                if lrc:
                    tagger.write_lyric_file(path, lrc)
                    lyric_done = True
                else:
                    errors.append("没有找到歌词")
            except Exception as e:
                errors.append(f"歌词处理失败: {e}")

        return {
            "status": "done", "title": title, "artist": artist,
            "coverDone": cover_done, "lyricDone": lyric_done, "errors": errors,
        }

    def api_song_search(self, source: str, keyword: str) -> Dict[str, Any]:
        try:
            if source == "netease":
                songs = netease.search_song(self._netease_base, keyword)
            elif source in ("tencent", "kuwo"):
                songs = meting.search(self._meting_base, source, keyword)
            else:
                return {"success": False, "message": "不支持的来源"}
            return {"success": True, "songs": songs}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def api_scrape_song(self, path: str, candidate: Dict, cover: bool = True, lyrics: bool = True) -> Dict[str, Any]:
        import requests

        try:
            music_root = str(Path(self._music_library_dir).resolve())
            abs_path = str(Path(path).resolve())
            if not (abs_path == music_root or abs_path.startswith(music_root + os.sep)):
                return {"success": False, "message": "文件路径不在音乐库范围内"}

            cover_done = lyric_done = False
            if cover:
                pic_url = self._fetch_cover_url(candidate)
                if pic_url:
                    img_res = requests.get(pic_url, timeout=20)
                    img_res.raise_for_status()
                    tagger.embed_cover(abs_path, img_res.content, "image/jpeg")
                    cover_done = True
            if lyrics:
                lrc = self._fetch_lyric(candidate)
                if lrc:
                    tagger.write_lyric_file(abs_path, lrc)
                    lyric_done = True

            return {"success": True, "coverDone": cover_done, "lyricDone": lyric_done}
        except Exception as e:
            return {"success": False, "message": str(e)}

    def api_scan_directory(self, sub_dir: str = "", cover: bool = True, lyrics: bool = True,
                            overwrite: bool = False) -> Dict[str, Any]:
        root = Path(self._music_library_dir) / sub_dir if sub_dir else Path(self._music_library_dir)
        if not root.is_dir():
            return {"success": False, "message": f"目录不存在: {root}"}

        processed = saved_cover = saved_lyric = skipped = 0
        need_manual = []
        errors = []

        for file_path in root.rglob("*"):
            if not file_path.is_file() or file_path.suffix.lower() not in tagger.AUDIO_EXTENSIONS:
                continue
            processed += 1
            try:
                result = self._scrape_one_file(str(file_path), cover, lyrics, overwrite)
            except Exception as e:
                errors.append(f"{file_path.name}: {e}")
                continue

            if result["status"] == "done":
                if result["coverDone"]:
                    saved_cover += 1
                if result["lyricDone"]:
                    saved_lyric += 1
                if result["errors"]:
                    errors.append(f"{result['artist']} - {result['title']}: {'; '.join(result['errors'])}")
            elif result["status"] == "needManual":
                need_manual.append(result)
            elif result["status"] == "skipped":
                skipped += 1

        self.save_data("need_manual", need_manual)

        return {
            "success": True,
            "processed": processed,
            "savedCover": saved_cover,
            "savedLyric": saved_lyric,
            "skipped": skipped,
            "needManualCount": len(need_manual),
            "errors": errors,
        }

    # ------------------------------------------------------------------
    # 自动监控
    # ------------------------------------------------------------------

    def _on_new_file(self, path: str):
        try:
            result = self._scrape_one_file(path, self._watch_cover, self._watch_lyrics, overwrite=False)
            status = self.get_data("watch_status") or {"processed": 0}
            status["processed"] = status.get("processed", 0) + 1
            self.save_data("watch_status", status)

            if result["status"] == "needManual":
                need_manual = self.get_data("need_manual") or []
                need_manual.append(result)
                self.save_data("need_manual", need_manual[-200:])

            logger.info(f"[MusicScraper] 自动处理: {path} -> {result}")
        except Exception as e:
            logger.error(f"[MusicScraper] 自动处理新文件失败: {path}, {e}")

    def _restart_watcher_if_needed(self):
        with self._watch_lock:
            self._stop_watcher_locked()

            if not (self._enabled and self._watch_enabled and self._music_library_dir):
                return

            watch_dir = str(Path(self._music_library_dir) / self._watch_subdir) if self._watch_subdir \
                else self._music_library_dir

            if not os.path.isdir(watch_dir):
                logger.error(f"[MusicScraper] 监控目录不存在: {watch_dir}")
                return

            self._watcher = DebouncedWatcher(
                watch_dir, self._on_new_file, extensions=tagger.AUDIO_EXTENSIONS
            )
            self._watcher.start()
            self.save_data("watch_status", {"processed": 0, "startedAt": time.time()})
            logger.info(f"[MusicScraper] 自动监控已启动: {watch_dir}")

    def _stop_watcher(self):
        with self._watch_lock:
            self._stop_watcher_locked()

    def _stop_watcher_locked(self):
        if self._watcher:
            self._watcher.stop()
            self._watcher = None

    def api_watch_status(self) -> Dict[str, Any]:
        status = self.get_data("watch_status") or {}
        return {
            "success": True,
            "watching": self._watcher is not None,
            "processed": status.get("processed", 0),
            "startedAt": status.get("startedAt"),
        }
