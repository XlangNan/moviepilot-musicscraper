# -*- coding: utf-8 -*-
"""
目录监控:新文件写入完成后触发回调。

watchdog 本身没有 chokidar 那种 awaitWriteFinish 机制,这里自己实现一个简单的去抖:
文件被创建/修改后先记下"待处理",每隔一段时间检查一次文件大小/mtime 是否还在变化,
稳定超过 stability_seconds 才算写完,再触发回调。避免处理到正在拷贝一半的文件。
"""
import os
import threading
import time
from pathlib import Path
from typing import Callable, Set

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class _PendingFile:
    __slots__ = ("path", "last_size", "last_seen")

    def __init__(self, path: str, size: int):
        self.path = path
        self.last_size = size
        self.last_seen = time.time()


class DebouncedWatcher:
    """
    用法:
        watcher = DebouncedWatcher(watch_dir, on_new_file, extensions={'.mp3', '.flac'})
        watcher.start()
        ...
        watcher.stop()
    """

    def __init__(
        self,
        watch_dir: str,
        on_new_file: Callable[[str], None],
        extensions: Set[str],
        stability_seconds: float = 5.0,
        poll_interval: float = 1.0,
    ):
        self.watch_dir = watch_dir
        self.on_new_file = on_new_file
        self.extensions = {e.lower() for e in extensions}
        self.stability_seconds = stability_seconds
        self.poll_interval = poll_interval

        self._pending: dict = {}
        self._lock = threading.Lock()
        self._observer = None
        self._poll_thread = None
        self._stopped = threading.Event()

    def start(self):
        handler = _Handler(self)
        self._observer = Observer()
        self._observer.schedule(handler, self.watch_dir, recursive=True)
        self._observer.start()

        self._stopped.clear()
        self._poll_thread = threading.Thread(target=self._poll_loop, daemon=True)
        self._poll_thread.start()

    def stop(self):
        self._stopped.set()
        if self._observer:
            self._observer.stop()
            self._observer.join(timeout=5)
        if self._poll_thread:
            self._poll_thread.join(timeout=self.poll_interval + 2)

    def _mark_pending(self, path: str):
        ext = Path(path).suffix.lower()
        if ext not in self.extensions:
            return
        try:
            size = os.path.getsize(path)
        except OSError:
            return
        with self._lock:
            self._pending[path] = _PendingFile(path, size)

    def _poll_loop(self):
        while not self._stopped.is_set():
            time.sleep(self.poll_interval)
            ready = []
            with self._lock:
                for path, pending in list(self._pending.items()):
                    try:
                        size = os.path.getsize(path)
                    except OSError:
                        # 文件消失了(可能是临时文件或者被移动了),不再关注
                        del self._pending[path]
                        continue

                    if size != pending.last_size:
                        pending.last_size = size
                        pending.last_seen = time.time()
                    elif time.time() - pending.last_seen >= self.stability_seconds:
                        ready.append(path)
                        del self._pending[path]

            for path in ready:
                try:
                    self.on_new_file(path)
                except Exception:
                    # 单个文件处理失败不应该影响监控继续跑,回调内部自己做好日志记录
                    pass


class _Handler(FileSystemEventHandler):
    def __init__(self, watcher: DebouncedWatcher):
        self.watcher = watcher

    def on_created(self, event):
        if not event.is_directory:
            self.watcher._mark_pending(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self.watcher._mark_pending(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self.watcher._mark_pending(event.dest_path)
