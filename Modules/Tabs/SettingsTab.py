from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QComboBox,
    QSpinBox,
    QLabel,
    QPushButton,
)

from PySide6.QtMultimedia import QMediaDevices
from PySide6.QtCore import Qt, Signal

from Modules.Config import Config
from Modules.Utils import Card, ToggleSwitch, MUTED

from pathlib import Path
import getpass
import sys
import os

import win32com.client
import win32com


class SettingsTab(QWidget):
    method_changed = Signal()

    def __init__(self):
        super().__init__()
        self.config = Config()

        # Structure
        self.preferences_container = Card("Adhan")
        self.settings_container = Card("Options")
        self.updates_container = Card("Updates")

        self.body = QVBoxLayout()
        self.body.setContentsMargins(14, 14, 14, 14)
        self.body.setSpacing(12)

        # Components
        self.audio_output_cbb = QComboBox()
        self.check_audio_devices()

        self.media_devices = QMediaDevices(self)
        self.media_devices.audioOutputsChanged.connect(self.check_audio_devices)

        self.adhan_caller_cbb = QComboBox()
        self.adhan_caller_cbb.addItems(self.config.ADHAN_CALLERS)
        self.adhan_caller_cbb.setCurrentIndex(
            int(self.config.settings["General"]["Adhan Caller"])
        )

        self.adhan_reminder_sb = QSpinBox()
        self.adhan_reminder_sb.setMaximum(60)
        self.adhan_reminder_sb.setValue(
            int(self.config.settings["General"]["Adhan Reminder"])
        )

        self.method_cbb = QComboBox()
        self.method_cbb.addItems(self.config.CALC_METHODS)
        self.method_cbb.setCurrentIndex(
            int(self.config.settings["General"]["Calculation Method"])
        )

        self.adhan_reminder_sb.setSuffix(" min")
        self.adhan_reminder_sb.setSpecialValueText("Off")
        self.adhan_reminder_sb.setMinimumWidth(100)

        self.startup_cb = ToggleSwitch()
        self.startup_cb.setChecked(self.check_startup())

        self.always_on_top_cb = ToggleSwitch()
        self.always_on_top_cb.setChecked(
            int(self.config.settings["General"]["Always On Top"])
        )

        self.auto_update_cb = ToggleSwitch()
        self.auto_update_cb.setChecked(
            self.config.settings["General"].get("Auto Update", "1") == "1"
        )

        self.version_lb = QLabel(f"Version {self.config.APP_VERSION}")
        self.update_status_lb = QLabel("")
        self.update_status_lb.setStyleSheet(f"color: {MUTED};")

        self.check_updates_btn = QPushButton("Check Now")
        self.check_updates_btn.setObjectName("SecondaryButton")
        self.check_updates_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        # Assembly
        self.preferences_container.add_row("Audio Output", self.audio_output_cbb, stretch_widget=True)
        self.preferences_container.add_row("Adhan Caller", self.adhan_caller_cbb, stretch_widget=True)
        self.preferences_container.add_row("Reminder Before Adhan", self.adhan_reminder_sb)
        self.body.addWidget(self.preferences_container)

        self.settings_container.add_row("Calculation Method", self.method_cbb, stretch_widget=True)
        self.settings_container.add_row("Launch On Startup", self.startup_cb)
        self.settings_container.add_row("Always On Top", self.always_on_top_cb)
        self.body.addWidget(self.settings_container)

        self.updates_container.add_row("Check For Updates Automatically", self.auto_update_cb)

        version_row = QHBoxLayout()
        version_info = QVBoxLayout()
        version_info.setSpacing(0)
        version_info.addWidget(self.version_lb)
        version_info.addWidget(self.update_status_lb)
        version_row.addLayout(version_info)
        version_row.addStretch(1)
        version_row.addWidget(self.check_updates_btn)
        self.updates_container.outer.addLayout(version_row)
        self.body.addWidget(self.updates_container)

        self.body.addStretch(1)
        self.setLayout(self.body)

        # Functionality
        self.audio_output_cbb.currentTextChanged.connect(self.on_audio_output_changed)
        self.adhan_caller_cbb.currentIndexChanged.connect(
            lambda i: self.config.update_settings("General", "Adhan Caller", i)
        )

        self.method_cbb.currentIndexChanged.connect(
            lambda i: self.config.update_settings("General", "Calculation Method", i)
        )
        self.method_cbb.currentIndexChanged.connect(self.method_changed)

        self.adhan_reminder_sb.valueChanged.connect(
            lambda i: self.config.update_settings("General", "Adhan Reminder", i)
        )

        self.startup_cb.stateChanged.connect(lambda: self.switch_startup())
        self.always_on_top_cb.stateChanged.connect(lambda: self.switch_always_on_top())
        self.auto_update_cb.stateChanged.connect(
            lambda: self.config.update_settings("General", "Auto Update", int(self.auto_update_cb.isChecked()))
        )

    def set_update_status(self, text):
        self.update_status_lb.setText(text)

    def on_audio_output_changed(self, text):
        if getattr(self, '_updating_audio_ui', False) or not text:
            return
        self.config.update_settings("General", "Audio Output", text)

    @staticmethod
    def check_startup():
        return Path(
            f"C:/Users/{getpass.getuser()}/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup/PyAdhan.lnk"
        ).is_file()

    def check_audio_devices(self):
        self._updating_audio_ui = True
        self.audio_output_cbb.blockSignals(True)
        self.audio_output_cbb.clear()

        audio_devices = [ad.description() for ad in QMediaDevices.audioOutputs()]
        if not audio_devices:
            self.audio_output_cbb.blockSignals(False)
            self._updating_audio_ui = False
            return

        self.audio_output_cbb.addItems(audio_devices)

        configured = self.config.settings["General"].get("Audio Output", "")
        if configured in audio_devices:
            self.audio_output_cbb.setCurrentText(configured)
        elif configured:
            default_dev = QMediaDevices.defaultAudioOutput()
            if not default_dev.isNull() and default_dev.description() in audio_devices:
                self.audio_output_cbb.setCurrentText(default_dev.description())
            else:
                self.audio_output_cbb.setCurrentIndex(0)
        else:
            default_dev = QMediaDevices.defaultAudioOutput()
            dev_name = default_dev.description() if not default_dev.isNull() else audio_devices[0]
            self.audio_output_cbb.setCurrentText(dev_name)
            self.config.update_settings("General", "Audio Output", dev_name)

        self.audio_output_cbb.blockSignals(False)
        self._updating_audio_ui = False

    def switch_startup(self):
        self.config.update_settings(
            "General", "Add To Startup", int(self.startup_cb.isChecked())
        )

        if not getattr(sys, "frozen", False):
            return

        path = f"C:/Users/{getpass.getuser()}/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup/PyAdhan.lnk"

        if self.startup_cb.isChecked():
            shell = win32com.client.Dispatch("WScript.Shell")

            shortcut = shell.CreateShortCut(path)
            shortcut.IconLocation = os.getcwd() + "/Resources/Icon.ico"
            shortcut.Targetpath = os.getcwd() + "/PyAdhan.exe"

            shortcut.save()

        else:
            os.remove(path)

    def switch_always_on_top(self):
        self.config.update_settings(
            "General", "Always On Top", int(self.always_on_top_cb.isChecked())
        )
        self.config.window.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint, self.always_on_top_cb.isChecked()
        )
        self.config.window.show()
