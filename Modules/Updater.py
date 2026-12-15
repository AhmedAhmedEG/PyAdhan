import subprocess
import tempfile
import zipfile
import shutil
import sys
import os
import re
from threading import Thread

import requests
from PySide6.QtCore import QObject, Signal, QTimer

from Modules.Config import Config

RELEASES_API = 'https://api.github.com/repos/AhmedAhmedEG/PyAdhan/releases/latest'
CHECK_INTERVAL_MS = 6 * 60 * 60 * 1000  # Every 6 hours
UPDATE_DIR = os.path.join(tempfile.gettempdir(), 'PyAdhanUpdate')


def parse_version(text):
    nums = re.findall(r'\d+', text or '')
    return tuple(int(n) for n in nums)


def is_frozen():
    return getattr(sys, 'frozen', False)


class Updater(QObject):
    """Checks GitHub releases for a newer PyAdhan build, downloads it, and swaps it in after the app exits."""

    checking = Signal()
    update_available = Signal(dict)       # {'version', 'notes', 'url', 'size'}
    up_to_date = Signal()
    check_failed = Signal(str)
    download_progress = Signal(int)       # 0-100
    download_failed = Signal(str)
    ready_to_install = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config()
        self.latest = None
        self._busy = False

        self.timer = QTimer(self)
        self.timer.setInterval(CHECK_INTERVAL_MS)
        self.timer.timeout.connect(lambda: self.check(silent=True))

    @property
    def auto_update_enabled(self):
        return self.config.settings['General'].get('Auto Update', '1') == '1'

    def start(self):
        # First check shortly after launch, then periodically
        if self.auto_update_enabled:
            QTimer.singleShot(5000, lambda: self.check(silent=True))
        self.timer.start()

    def check(self, silent=False):
        if self._busy:
            return
        if silent and not self.auto_update_enabled:
            return

        self._busy = True
        self.checking.emit()
        Thread(target=self._check_worker, args=(silent,), daemon=True).start()

    def _check_worker(self, silent):
        result, payload = None, None

        try:
            res = requests.get(RELEASES_API, timeout=10, headers={'Accept': 'application/vnd.github+json'})
            res.raise_for_status()
            data = res.json()

            remote_version = data.get('tag_name', '')
            asset = next((a for a in data.get('assets', []) if a.get('name', '').lower().endswith('.zip')), None)

            if asset and parse_version(remote_version) > parse_version(self.config.APP_VERSION):
                self.latest = {'version': remote_version.lstrip('vV'),
                               'notes': data.get('body', '') or '',
                               'url': asset['browser_download_url'],
                               'size': asset.get('size', 0)}
                result, payload = 'available', self.latest
            else:
                result = 'up_to_date'

        except Exception as e:
            result, payload = 'failed', str(e)

        # Clear the busy flag before notifying, so a handler can start the download right away
        self._busy = False

        if result == 'available':
            self.update_available.emit(payload)
        elif result == 'up_to_date':
            self.up_to_date.emit()
        elif not silent:
            self.check_failed.emit(payload)

    def download(self):
        if self._busy or not self.latest:
            return

        self._busy = True
        Thread(target=self._download_worker, daemon=True).start()

    def _download_worker(self):
        try:
            shutil.rmtree(UPDATE_DIR, ignore_errors=True)
            os.makedirs(UPDATE_DIR, exist_ok=True)

            zip_path = os.path.join(UPDATE_DIR, 'update.zip')
            extract_dir = os.path.join(UPDATE_DIR, 'files')

            with requests.get(self.latest['url'], stream=True, timeout=30) as res:
                res.raise_for_status()
                total = int(res.headers.get('Content-Length', 0)) or self.latest['size'] or 0
                done = 0
                last_pct = -1

                with open(zip_path, 'wb') as f:
                    for chunk in res.iter_content(chunk_size=256 * 1024):
                        f.write(chunk)
                        done += len(chunk)

                        if total:
                            pct = min(99, int(done * 100 / total))
                            if pct != last_pct:
                                last_pct = pct
                                self.download_progress.emit(pct)

            with zipfile.ZipFile(zip_path) as z:
                z.extractall(extract_dir)

            if not os.path.isfile(os.path.join(extract_dir, 'PyAdhan.exe')):
                raise RuntimeError('Downloaded package does not contain PyAdhan.exe')

            self._busy = False
            self.download_progress.emit(100)
            self.ready_to_install.emit()

        except Exception as e:
            self._busy = False
            self.download_failed.emit(str(e))

    @staticmethod
    def build_update_script(extract_dir, install_dir, pid, relaunch=True):
        """Batch script that waits for `pid` to exit, copies the new files over the install, then relaunches."""
        start_line = f'start "" "{os.path.join(install_dir, 'PyAdhan.exe')}"' if relaunch else ''

        return f'''@echo off
chcp 65001 >NUL
setlocal
:wait
"%SystemRoot%\\System32\\tasklist.exe" /FI "PID eq {pid}" /NH 2>NUL | "%SystemRoot%\\System32\\find.exe" " {pid} " >NUL
if not errorlevel 1 (
    "%SystemRoot%\\System32\\PING.EXE" -n 2 127.0.0.1 >NUL
    goto wait
)
"%SystemRoot%\\System32\\robocopy.exe" "{extract_dir}" "{install_dir}" /E /IS /IT /R:5 /W:1 /NFL /NDL /NJH /NJS /XF Settings.ini PrayerTimesDay.pkl >NUL
{start_line}
(goto) 2>nul & rmdir /S /Q "{os.path.dirname(extract_dir)}"
'''

    @classmethod
    def install_and_restart(cls):
        """Spawns a detached script that swaps in the downloaded update once this process exits."""
        if not is_frozen():
            return False

        install_dir = os.path.dirname(sys.executable)
        extract_dir = os.path.join(UPDATE_DIR, 'files')
        script_path = os.path.join(UPDATE_DIR, 'apply_update.bat')

        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(cls.build_update_script(extract_dir, install_dir, os.getpid()))

        subprocess.Popen(['cmd', '/c', script_path],
                         creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP,
                         close_fds=True)
        return True
