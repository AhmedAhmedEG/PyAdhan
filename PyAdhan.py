from PySide6.QtWidgets import (
    QApplication,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QProgressBar
)

from PySide6.QtGui import QIcon, QDesktopServices
from PySide6.QtCore import Qt, QUrl
from PySide6.QtMultimedia import QMediaPlayer

from Modules.Tabs.HomeTab import HomeTab
from Modules.Tabs.SettingsTab import SettingsTab
from Modules.Updater import Updater, is_frozen
from Modules.AdhanOverlay import AdhanOverlay
from Modules.Utils import (
    CustomSystemTrayIcon,
    ModernMainWindow,
    get_palette,
    get_stylesheet,
    ModernTabWidget
)

from Modules.Config import Config

RELEASES_PAGE = 'https://github.com/AhmedAhmedEG/PyAdhan/releases/latest'


class UpdateBanner(QFrame):

    def __init__(self):
        super().__init__()
        self.setObjectName('UpdateBanner')
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        body = QVBoxLayout(self)
        body.setContentsMargins(14, 10, 8, 10)
        body.setSpacing(6)

        row = QHBoxLayout()
        row.setSpacing(8)

        self.message_lb = QLabel()
        self.message_lb.setWordWrap(True)

        self.action_btn = QPushButton('Update')
        self.action_btn.setObjectName('PrimaryButton')
        self.action_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.close_btn = QPushButton('\uE8BB')
        self.close_btn.setObjectName('BannerCloseButton')
        self.close_btn.setFixedSize(24, 24)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        row.addWidget(self.message_lb, 1)
        row.addWidget(self.action_btn)
        row.addWidget(self.close_btn, alignment=Qt.AlignmentFlag.AlignTop)

        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 100)
        self.progress.hide()

        body.addLayout(row)
        body.addWidget(self.progress)



class PyAdhan(ModernMainWindow):

    def __init__(self):
        super().__init__()
        self.config = Config()
        self.window_frame.set_title('PyAdhan')
        self.window_frame.set_icon('Resources/Icon.ico')

        # Structure
        self.central = QWidget()
        self.central_body = QVBoxLayout(self.central)
        self.central_body.setContentsMargins(0, 0, 0, 0)
        self.central_body.setSpacing(0)

        self.container = ModernTabWidget()
        self.container.setTabPosition(QTabWidget.TabPosition.South)

        # Components
        self.home_tab = HomeTab()
        self.settings_tab = SettingsTab()

        self.update_banner = UpdateBanner()
        self.update_banner.hide()

        self.updater = Updater(self)

        # Assembly
        self.container.addTab(self.home_tab, 'Home')
        self.container.addTab(self.settings_tab, 'Settings')

        self.banner_wrap = QVBoxLayout()
        self.banner_wrap.setContentsMargins(0, 0, 0, 0)
        self.banner_wrap.addWidget(self.update_banner)

        self.central_body.addLayout(self.banner_wrap)
        self.central_body.addWidget(self.container)
        self.main_window.setCentralWidget(self.central)

        self.adhan_overlay = AdhanOverlay(self.central)

        # Functionality
        self.settings_tab.method_changed.connect(lambda: self.home_tab.update_prayer_times(reset=True))
        self.settings_tab.method_changed.connect(lambda: self.home_tab.tick())

        self.home_tab.adhan_started.connect(self.adhan_overlay.show_adhan)
        self.adhan_overlay.stop_requested.connect(self.home_tab.stop_all_audio)
        self.adhan_overlay.stop_requested.connect(self.adhan_overlay.dismiss)
        self.home_tab.adhan_player.playbackStateChanged.connect(
            lambda state: self.adhan_overlay.dismiss() if state == QMediaPlayer.PlaybackState.StoppedState else None
        )

        self.settings_tab.check_updates_btn.clicked.connect(lambda: self.updater.check(silent=False))
        self.update_banner.action_btn.clicked.connect(self.on_update_clicked)
        self.update_banner.close_btn.clicked.connect(lambda: self.set_banner_visible(False))

        self.updater.checking.connect(lambda: self.settings_tab.set_update_status('Checking for updates...'))
        self.updater.up_to_date.connect(lambda: self.settings_tab.set_update_status('You are up to date'))
        self.updater.check_failed.connect(lambda e: self.settings_tab.set_update_status("Couldn't check for updates"))
        self.updater.update_available.connect(self.show_update_available)
        self.updater.download_progress.connect(self.on_download_progress)
        self.updater.download_failed.connect(self.on_download_failed)
        self.updater.ready_to_install.connect(self.on_ready_to_install)

        self.updater.start()

    def show_update_available(self, info):
        self.settings_tab.set_update_status(f"Version {info['version']} is available")
        self.update_banner.message_lb.setText(f"<b>PyAdhan {info['version']}</b> is available.")
        self.update_banner.action_btn.setText('Update' if is_frozen() else 'View Release')
        self.update_banner.action_btn.setEnabled(True)
        self.update_banner.progress.hide()
        self.set_banner_visible(True)

        if self.config.tray_icon and not self.isVisible():
            self.config.tray_icon.showMessage('Update Available',
                                              f"PyAdhan {info['version']} is ready to download",
                                              QIcon('Resources/Icon.png'))

    def set_banner_visible(self, visible):
        # Margins only while shown, so the hidden banner leaves no gap above the tabs
        self.banner_wrap.setContentsMargins(*((14, 14, 14, 0) if visible else (0, 0, 0, 0)))
        self.update_banner.setVisible(visible)

    def on_update_clicked(self):
        if not is_frozen():
            QDesktopServices.openUrl(QUrl(RELEASES_PAGE))
            return

        if self.update_banner.action_btn.text() == 'Restart':
            if self.updater.install_and_restart():
                QApplication.quit()
            return

        self.update_banner.action_btn.setEnabled(False)
        self.update_banner.message_lb.setText('Downloading update...')
        self.update_banner.progress.setValue(0)
        self.update_banner.progress.show()
        self.updater.download()

    def on_download_progress(self, pct):
        self.update_banner.progress.setValue(pct)
        self.update_banner.message_lb.setText(f'Downloading update... {pct}%')

    def on_download_failed(self, error):
        self.update_banner.progress.hide()
        self.update_banner.message_lb.setText('Download failed. Check your connection and try again.')
        self.update_banner.action_btn.setText('Retry')
        self.update_banner.action_btn.setEnabled(True)

    def on_ready_to_install(self):
        self.update_banner.progress.hide()
        self.update_banner.message_lb.setText('Update downloaded. Restart PyAdhan to finish installing.')
        self.update_banner.action_btn.setText('Restart')
        self.update_banner.action_btn.setEnabled(True)


def setup_app(app):
    app.setStyle('Fusion')
    app.setPalette(get_palette())
    app.setStyleSheet(get_stylesheet())


if '__main__' in __name__:
    app = QApplication([])
    setup_app(app)

    config = Config()

    config.window = PyAdhan()
    config.window.show()

    config.tray_icon = CustomSystemTrayIcon(QIcon("Resources/Icon.png"), config.window)
    config.tray_icon.show()

    config.window.home_tab.tick()
    config.window.settings_tab.switch_always_on_top()

    app.exec()
