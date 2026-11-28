# Copyright (C) 2026 isostra (Meguustudio)
# SPDX-License-Identifier: GPL-3.0-or-later

from PyQt6.QtCore import QObject, pyqtSignal, QThreadPool
from PyQt6.QtGui import QPixmap
from lootradar_app.workers import ImageDownloadWorker

class ImageManager(QObject):
    """
    Centralized image cache and downloader.
    Prevents duplicate network requests for the same image and coordinates downloads.
    """
    image_downloaded = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.cache = {}  # url -> QPixmap
        self.active_downloads = set()

    def get_image(self, url):
        if not url:
            return None
        if url in self.cache:
            return self.cache[url]
        if url in self.active_downloads:
            return None

        self.active_downloads.add(url)
        worker = ImageDownloadWorker(url)
        worker.signals.downloaded.connect(self._on_download_complete)
        worker.signals.failed.connect(self._on_download_failed)
        QThreadPool.globalInstance().start(worker)
        return None

    def _on_complete_on_main(self, url, data):
        pixmap = QPixmap()
        if pixmap.loadFromData(data):
            self.cache[url] = pixmap
        self.active_downloads.discard(url)
        self.image_downloaded.emit(url)

    def _on_download_complete(self, url, data):
        self._on_complete_on_main(url, data)

    def _on_download_failed(self, url):
        self.active_downloads.discard(url)
