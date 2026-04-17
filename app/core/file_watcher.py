import os
import asyncio
import hashlib
from typing import Callable, Set
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileMovedEvent
from app.core.config import settings
from app.core.audio_tagger import AudioTagger
from app.core.database import db


class AudioFileHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable = None):
        self.callback = callback
        self.processing = set()

    def on_created(self, event):
        if not event.is_directory:
            self._handle_file(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._handle_file(event.dest_path)

    def _handle_file(self, filepath: str):
        if not AudioTagger.is_supported(filepath):
            return

        file_id = hashlib.md5(filepath.encode()).hexdigest()

        if file_id in self.processing:
            return

        self.processing.add(file_id)

        try:
            filename = os.path.basename(filepath)
            db.add_or_update_file(file_id=file_id, filepath=filepath, filename=filename)

            if self.callback:
                asyncio.create_task(self.callback(file_id, filepath))
        finally:
            self.processing.discard(file_id)


class FileWatcher:
    def __init__(self, callback: Callable = None):
        self.callback = callback
        self.observer: Observer = None
        self.handler: AudioFileHandler = None
        self.watch_path = settings.audio_dir
        self._running = False

    def start(self):
        if not settings.watcher_enabled:
            return

        if self._running:
            return

        os.makedirs(self.watch_path, exist_ok=True)

        self.handler = AudioFileHandler(self.callback)
        self.observer = Observer()
        self.observer.schedule(self.handler, self.watch_path, recursive=True)
        self.observer.start()
        self._running = True

        self._scan_existing_files()

    def stop(self):
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self._running = False

    def _scan_existing_files(self):
        for root, dirs, files in os.walk(self.watch_path):
            for filename in files:
                filepath = os.path.join(root, filename)
                if AudioTagger.is_supported(filepath):
                    self.handler._handle_file(filepath)
