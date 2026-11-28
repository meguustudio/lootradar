# Copyright (C) 2026 isostra (Meguustudio)
# SPDX-License-Identifier: GPL-3.0-or-later

import socket
import requests
from PyQt6.QtCore import QThread, pyqtSignal, QRunnable, QObject

class FetchDataWorker(QThread):
    """
    Worker thread that asynchronously fetches the giveaway data from the GamerPower API.
    Ensures the GUI does not freeze during the network request.
    """
    finished = pyqtSignal(list, str)  # (data, error_message)

    def run(self):
        headers = {"User-Agent": "LootRadar/1.0"}
        try:
            response = requests.get("https://www.gamerpower.com/api/giveaways", headers=headers, timeout=10)
            if response.status_code == 200:
                self.finished.emit(response.json(), "")
            else:
                self.finished.emit([], f"Server returned status code {response.status_code}")
        except Exception as e:
            self.finished.emit([], str(e))


class ImageDownloadSignals(QObject):
    """Signals for the asynchronous image download worker."""
    downloaded = pyqtSignal(str, bytes)
    failed = pyqtSignal(str)


class ImageDownloadWorker(QRunnable):
    """
    Runnable task executed in a thread pool to fetch card thumbnails asynchronously.
    """
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.signals = ImageDownloadSignals()

    def run(self):
        headers = {"User-Agent": "LootRadar/1.0"}
        try:
            response = requests.get(self.url, headers=headers, timeout=10)
            if response.status_code == 200:
                self.signals.downloaded.emit(self.url, response.content)
            else:
                self.signals.failed.emit(self.url)
        except Exception:
            self.signals.failed.emit(self.url)


class NetworkCheckWorker(QThread):
    """
    Background worker that checks internet connectivity by attempting to connect
    to Cloudflare/Google DNS. Prevents blocking the main GUI thread.
    """
    status_checked = pyqtSignal(bool)

    def run(self):
        try:
            socket.setdefaulttimeout(1.5)
            # Try connecting to Google DNS (8.8.8.8) on port 53 (DNS)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
            self.status_checked.emit(True)
        except Exception:
            self.status_checked.emit(False)

