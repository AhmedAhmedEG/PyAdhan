import sys

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, QFrame, QSystemTrayIcon, QMenu, QHBoxLayout,
                               QMainWindow, QProgressBar, QApplication, QTabWidget, QGraphicsOpacityEffect, QCheckBox,
                               QSizePolicy)
from PySide6.QtCore import (QRunnable, Signal, QObject, Slot, QSize, Qt, QRect, QEvent, QPoint, QPropertyAnimation,
                            QEasingCurve, QParallelAnimationGroup)
from PySide6.QtGui import QGuiApplication, QPainter, QBrush, QColor, QIcon, QPixmap, QFont, QPalette, QPen
from PySide6 import QtGui

from datetime import datetime


def clear_layout(layout):

    while layout.count():
        child = layout.takeAt(0)

        if child.widget():
            child.widget().deleteLater()


def get_palette():
    palette = QPalette()

    palette.setColor(QPalette.Window, QColor('#cbcbcb'))
    palette.setColor(QPalette.WindowText, QColor('#000000'))
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor('#808080'))

    palette.setColor(QPalette.Button, QColor('#cfcfcf'))  # Changes the background color of QPushButton, QTabBar and QTabWidget.
    palette.setColor(QPalette.ButtonText, QColor('#000000'))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor('#808080'))

    palette.setColor(QPalette.Base, QColor('#dddddd'))  # Changes background color of text input widgets.

    palette.setColor(QPalette.Highlight, QColor('#2a82da'))
    palette.setColor(QPalette.Disabled, QPalette.Highlight, QColor('#808080'))

    palette.setColor(QPalette.HighlightedText, QColor('#dddddd'))
    palette.setColor(QPalette.Disabled, QPalette.HighlightedText, QColor('#808080'))

    palette.setColor(QPalette.Text, QColor('#000000'))  # Changes GroupBox, LineEdit and QDocument text color. Also Changes Checkbox check mark color.
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor('#808080'))

    palette.setColor(QPalette.ToolTipBase, Qt.white)
    palette.setColor(QPalette.ToolTipText, Qt.white)

    return palette


# Theme colors (same family as the palette above)
BG = '#cbcbcb'
SURFACE = '#dddddd'
CONTROL = '#cfcfcf'
CONTROL_HOVER = '#c4c4c4'
BORDER = '#bdbdbd'
ACCENT = '#2b579a'
ACCENT_DARK = '#234a84'
HIGHLIGHT = '#2a82da'
TEXT = '#000000'
MUTED = '#6f6f6f'
GREEN = '#008000'
RED = '#d9534f'
RED_DARK = '#c9302c'


def get_stylesheet():
    return f'''
    QWidget {{
        font-family: "Segoe UI";
        font-size: 13px;
        font-weight: 500;
        color: {TEXT};
    }}

    /* Title bar */
    #ModernTitleBar {{
        background: {ACCENT};
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
    }}
    #ModernTitleBar QLabel {{
        color: #ffffff;
        font-size: 13px;
        font-weight: 600;
        background: transparent;
    }}
    #TitleBarButton, #TitleBarCloseButton {{
        color: #ffffff;
        background: transparent;
        border: none;
        border-radius: 6px;
        font-family: "Segoe MDL2 Assets";
        font-size: 10px;
    }}
    #TitleBarButton:hover {{ background: rgba(255, 255, 255, 0.16); }}
    #TitleBarButton:pressed {{ background: rgba(255, 255, 255, 0.26); }}
    #TitleBarCloseButton:hover {{ background: {RED}; }}
    #TitleBarCloseButton:pressed {{ background: {RED_DARK}; }}

    /* Cards */
    #Card {{
        background: {SURFACE};
        border-radius: 10px;
    }}
    #CardTitle {{
        color: {MUTED};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        background: transparent;
    }}
    #Card QLabel {{ background: transparent; }}

    /* Hero card */
    #HeroCard {{
        background: {ACCENT};
        border-radius: 12px;
    }}
    #HeroCard QLabel {{ color: #ffffff; background: transparent; }}
    #HeroCaption {{ font-size: 11px; font-weight: 700; letter-spacing: 1px; color: rgba(255, 255, 255, 0.75); }}
    #HeroCountdown {{ font-size: 56px; font-weight: 600; }}
    #HeroSubtitle {{ font-size: 14px; font-weight: 600; color: rgba(255, 255, 255, 0.9); }}

    /* Inputs */
    QComboBox, QSpinBox {{
        background: {CONTROL};
        border: 1px solid transparent;
        border-radius: 6px;
        padding: 5px 10px;
        min-height: 20px;
    }}
    QComboBox:hover, QSpinBox:hover {{ border: 1px solid {HIGHLIGHT}; }}
    QComboBox:focus, QSpinBox:focus {{ border: 1px solid {HIGHLIGHT}; }}
    QComboBox::drop-down {{
        border: none;
        width: 26px;
    }}
    QComboBox::down-arrow {{
        image: url(Resources/UI/chevron-down.svg);
        width: 12px;
        height: 12px;
    }}
    QComboBox QAbstractItemView {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 6px;
        padding: 4px;
        outline: none;
        selection-background-color: {HIGHLIGHT};
        selection-color: #ffffff;
    }}
    QSpinBox::up-button, QSpinBox::down-button {{
        width: 22px;
        border: none;
        background: transparent;
    }}
    QSpinBox::up-button:hover, QSpinBox::down-button:hover {{ background: {CONTROL_HOVER}; border-radius: 4px; }}
    QSpinBox::up-arrow {{ image: url(Resources/UI/chevron-up.svg); width: 10px; height: 10px; }}
    QSpinBox::down-arrow {{ image: url(Resources/UI/chevron-down.svg); width: 10px; height: 10px; }}

    /* Buttons */
    QPushButton#PrimaryButton {{
        background: {ACCENT};
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 6px 14px;
        font-weight: 600;
    }}
    QPushButton#PrimaryButton:hover {{ background: {ACCENT_DARK}; }}
    QPushButton#PrimaryButton:disabled {{ background: {CONTROL}; color: {MUTED}; }}
    QPushButton#SecondaryButton {{
        background: {CONTROL};
        color: {TEXT};
        border: none;
        border-radius: 6px;
        padding: 6px 14px;
        font-weight: 600;
    }}
    QPushButton#SecondaryButton:hover {{ background: {CONTROL_HOVER}; }}
    QPushButton#SecondaryButton:disabled {{ color: {MUTED}; }}

    /* Update banner */
    #UpdateBanner {{
        background: rgba(42, 130, 218, 0.16);
        border-radius: 10px;
    }}
    #UpdateBanner QLabel {{ background: transparent; }}
    #BannerCloseButton {{
        background: transparent;
        border: none;
        color: {MUTED};
        font-family: "Segoe MDL2 Assets";
        font-size: 9px;
        border-radius: 4px;
    }}
    #BannerCloseButton:hover {{ background: {CONTROL}; color: {TEXT}; }}
    QProgressBar {{
        background: {CONTROL};
        border: none;
        border-radius: 2px;
        max-height: 4px;
    }}
    QProgressBar::chunk {{ background: {HIGHLIGHT}; border-radius: 2px; }}

    /* Bottom navigation */
    QTabWidget::pane {{ border: none; }}
    QTabBar {{
        background: {SURFACE};
        border-bottom-left-radius: 10px;
        border-bottom-right-radius: 10px;
    }}
    QTabBar::tab {{
        background: transparent;
        color: {MUTED};
        border: none;
        border-top: 3px solid transparent;
        padding: 9px 0px 10px 0px;
        font-weight: 600;
    }}
    QTabBar::tab:hover {{ color: {TEXT}; }}
    QTabBar::tab:selected {{
        color: {ACCENT};
        border-top: 3px solid {ACCENT};
    }}

    QToolTip {{
        background: {TEXT};
        color: #ffffff;
        border: none;
        padding: 4px 8px;
    }}
    '''


class Card(QFrame):
    """Flat rounded surface with an optional small-caps title."""

    def __init__(self, title=None, parent=None):
        super().__init__(parent)
        self.setObjectName('Card')
        self.setAttribute(Qt.WA_StyledBackground, True)

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(16, 12, 16, 14)
        self.outer.setSpacing(8)

        if title:
            self.title_lb = QLabel(title.upper())
            self.title_lb.setObjectName('CardTitle')
            self.title_lb.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
            self.outer.addWidget(self.title_lb)

    def add_row(self, label, widget, stretch_widget=False):
        row = QHBoxLayout()
        row.setSpacing(16)
        lb = QLabel(label)
        row.addWidget(lb)
        row.addStretch(1)

        if stretch_widget:
            widget.setMinimumWidth(240)
        row.addWidget(widget)
        self.outer.addLayout(row)
        return lb


class ToggleSwitch(QCheckBox):
    """Flat on/off switch drawn in the theme colors."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(40, 22)

    def sizeHint(self):
        return QSize(40, 22)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)

        track = QColor(ACCENT) if self.isChecked() else QColor(BORDER)
        if not self.isEnabled():
            track = QColor(CONTROL)

        p.setBrush(track)
        p.drawRoundedRect(QRect(0, 0, self.width(), self.height()), self.height() / 2, self.height() / 2)

        d = self.height() - 6
        x = self.width() - d - 3 if self.isChecked() else 3
        p.setBrush(QColor('#ffffff'))
        p.drawEllipse(QRect(x, 3, d, d))


class PrayerTimesDay:

    def __init__(self, timings_data, date=None):
        if isinstance(timings_data, dict):
            if 'timings' in timings_data:
                raw_timings = timings_data['timings']
            elif 'data' in timings_data and 'timings' in timings_data['data']:
                raw_timings = timings_data['data']['timings']
            else:
                raw_timings = timings_data
        else:
            raw_timings = timings_data

        self.raw_times = {
            'Fajr': raw_timings['Fajr'].split(' ')[0],
            'Dhuhr': raw_timings['Dhuhr'].split(' ')[0],
            'Asr': raw_timings['Asr'].split(' ')[0],
            'Maghrib': raw_timings['Maghrib'].split(' ')[0],
            'Isha': raw_timings['Isha'].split(' ')[0],
        }
        self.saved_date = date or datetime.now().date()

    def get_prayer_times(self, target_date=None):
        if target_date is None:
            target_date = datetime.now().date()

        prayer_times = []
        for key in ['Fajr', 'Dhuhr', 'Asr', 'Maghrib', 'Isha']:
            pt_str = self.raw_times[key]
            t = datetime.strptime(pt_str, '%H:%M').time()
            dt = datetime.combine(target_date, t)
            prayer_times.append(dt)

        return prayer_times


class ModernTitleBar(QFrame):
    closed = Signal()

    def __init__(self, title='', icon=None, movable=True, closable=True, maximizable=False, minimizable=True):
        super().__init__()
        self.setObjectName('ModernTitleBar')
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedHeight(38)

        self.movable = movable
        self.maximizable = maximizable
        self.minimizable = minimizable

        self.minimize_size = None
        self.window_offset = None
        self.font_size = 11

        # Structure
        self.body = QHBoxLayout()
        self.body.setSpacing(4)
        self.body.setContentsMargins(12, 0, 6, 0)

        # Components
        self.icon = QLabel()
        if icon is not None:
            self.set_icon(icon)

        else:
            self.icon.hide()

        self.title = QLabel(title)

        # Glyphs from Segoe MDL2 Assets: ChromeMinimize, ChromeMaximize, ChromeClose
        self.minimize_btn = self._make_button('\uE921', 'TitleBarButton')

        if maximizable:
            self.maximize_btn = self._make_button('\uE922', 'TitleBarButton')

        self.exit_btn = self._make_button('\uE8BB', 'TitleBarCloseButton')

        # Assembly
        self.body.addWidget(self.icon, alignment=Qt.AlignVCenter)
        self.body.addSpacing(4)
        self.body.addWidget(self.title, alignment=Qt.AlignVCenter)

        self.body.addStretch(1)

        if minimizable:
            self.body.addWidget(self.minimize_btn, alignment=Qt.AlignVCenter)

        if maximizable:
            self.body.addWidget(self.maximize_btn, alignment=Qt.AlignVCenter)

        if closable:
            self.body.addWidget(self.exit_btn, alignment=Qt.AlignVCenter)

        # self.body.addWidget(HSeparator(height=2), 1, 0, 1, 4)
        self.setLayout(self.body)

        # Functionality
        self.minimize_btn.clicked.connect(self.minimize)

        if maximizable:
            self.maximize_btn.clicked.connect(self.maximize)

        self.exit_btn.clicked.connect(self.exit)

    @staticmethod
    def _make_button(glyph, object_name):
        btn = QPushButton(glyph)
        btn.setObjectName(object_name)
        btn.setFixedSize(34, 28)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        return btn

    def set_title(self, title: str) -> None:
        self.title.setText(title)
        self.parent().setWindowTitle(title)

    def set_icon(self, icon: str):
        self.parent().setWindowIcon(QIcon(icon))

        self.icon.setPixmap(QPixmap(icon).scaled(18, 18, mode=Qt.SmoothTransformation))
        self.icon.setFixedSize(QSize(18, 18))
        self.icon.show()

    def minimize(self):
        parent = self.parent()
        if parent:
            if hasattr(parent, 'stretch_direction'):
                parent.stretch_direction = None
            if hasattr(parent, 'anchor'):
                parent.anchor = None
            parent.unsetCursor()
            parent.showMinimized()

    def maximize(self):

        if self.parent().size() == QGuiApplication.screens()[0].size():
            self.parent().resize(self.minimize_size)
            self.parent().move(
                QGuiApplication.screens()[0].geometry().center() - self.parent().frameGeometry().center())

        else:
            self.minimize_size = self.parent().size()

            self.parent().resize(QGuiApplication.screens()[0].size())
            self.parent().move(QPoint(0, 0))

    def exit(self):
        self.closed.emit()
        self.parent().hide()

    def mouseDoubleClickEvent(self, e: QtGui.QMouseEvent) -> None:
        if self.maximizable:
            self.maximize()
        else:
            e.accept()

    def mousePressEvent(self, e: QtGui.QMouseEvent) -> None:
        super().mousePressEvent(e)

        if not self.movable:
            return

        self.window_offset = e.position()

    def mouseMoveEvent(self, e: QtGui.QMouseEvent) -> None:
        super().mouseMoveEvent(e)

        if not self.movable:
            return

        pos = QPoint(e.globalPosition().x() - self.window_offset.x(), e.globalPosition().y() - self.window_offset.y())

        self.pos_anim = QPropertyAnimation(self.parent(), b'pos')
        self.pos_anim.setEndValue(pos)
        self.pos_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
        self.pos_anim.setDuration(400)

        self.pos_anim.start()


class ModernMainWindow(QFrame):
    animation_starting = Signal()
    animation_finished = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowMinimizeButtonHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMouseTracking(True)

        self.anim_duration = 400
        self.stretch_direction = None
        self.cursor_changed = False
        self.anchor = None

        # Structure
        self.body = QVBoxLayout()
        self.body.setSpacing(0)
        self.body.setContentsMargins(0, 0, 0, 0)

        # Components
        self.window_frame = ModernTitleBar()
        self.window_frame.setCursor(Qt.CursorShape.ArrowCursor)

        self.main_window = QMainWindow()
        self.main_window.setCursor(Qt.CursorShape.ArrowCursor)
        self.main_window.setContentsMargins(0, 0, 0, 0)

        # Assembly
        self.body.addWidget(self.window_frame)
        self.body.addWidget(self.main_window, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(self.body)

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.WindowStateChange:
            self.stretch_direction = None
            self.anchor = None
            self.unsetCursor()
            if hasattr(self, 'window_frame') and not getattr(self.window_frame, 'maximizable', False):
                if self.isMaximized():
                    self.showNormal()
        super().changeEvent(event)

    def showEvent(self, event: QtGui.QShowEvent) -> None:
        self.stretch_direction = None
        self.anchor = None
        self.unsetCursor()
        super().showEvent(event)

    def hideEvent(self, event: QtGui.QHideEvent) -> None:
        self.stretch_direction = None
        self.anchor = None
        self.unsetCursor()
        super().hideEvent(event)

    def eventFilter(self, watched: QObject, e: QEvent) -> bool:

        if isinstance(watched, QProgressBar):
            return False

        if e.type() == QEvent.Type.MouseMove:
            pos = self.mapFromGlobal(e.globalPosition().toPoint())
            self.check_corners(pos)

            if self.anchor:
                self.mouseMoveEvent(e)
                return True
            else:
                return False

        if e.type() == QEvent.Type.MouseButtonPress and self.stretch_direction:
            self.mousePressEvent(e)
            return False

        if e.type() == QEvent.Type.MouseButtonRelease and self.stretch_direction:
            self.mouseReleaseEvent(e)
            return False

        if e.type() == QEvent.Type.Leave:
            if not self.anchor:
                self.stretch_direction = None
                self.unsetCursor()

        return False

    def leaveEvent(self, event: QEvent) -> None:
        if not self.anchor:
            self.stretch_direction = None
            self.unsetCursor()
        super().leaveEvent(event)

    def mousePressEvent(self, e: QtGui.QMouseEvent) -> None:
        super().mousePressEvent(e)

        if self.stretch_direction:
            self.anchor = e.globalPosition()

    def mouseReleaseEvent(self, e: QtGui.QMouseEvent) -> None:
        super().mouseReleaseEvent(e)

        if e.button() != Qt.MouseButtons.LeftButton:
            return

        self.anchor = None
        self.stretch_direction = None
        pos = self.mapFromGlobal(e.globalPosition().toPoint())
        self.check_corners(pos)
        self.animation_finished.emit()

    def mouseMoveEvent(self, e: QtGui.QMouseEvent) -> None:
        super().mouseMoveEvent(e)
        pos = self.mapFromGlobal(e.globalPosition().toPoint())
        self.check_corners(pos)

        if self.anchor:
            self.animation_starting.emit()

            if self.stretch_direction == 'r':
                delta = e.globalPosition().x() - (self.width() + self.pos().x())

                self.size_anim = QPropertyAnimation(self, b"size")
                self.size_anim.setEndValue(QSize(self.width() + delta, self.height()))
                self.size_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
                self.size_anim.setDuration(self.anim_duration)
                self.size_anim.start()

            elif self.stretch_direction == 'l':
                delta = self.pos().x() - e.globalPosition().x()

                if self.width() + delta < self.minimumWidth():
                    return

                self.animation = QParallelAnimationGroup()

                pos_anim = QPropertyAnimation(self, b'pos')
                pos_anim.setEndValue(QPoint(self.pos().x() - delta, self.pos().y()))
                pos_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
                pos_anim.setDuration(self.anim_duration)

                size_anim = QPropertyAnimation(self, b"size")
                size_anim.setEndValue(QSize(self.width() + delta, self.height()))
                size_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
                size_anim.setDuration(self.anim_duration)

                self.animation.addAnimation(pos_anim)
                self.animation.addAnimation(size_anim)

                self.animation.start()

            elif self.stretch_direction == 'u':
                delta = self.pos().y() - e.globalPosition().y()

                if self.height() + delta < self.minimumHeight():
                    return

                self.animation = QParallelAnimationGroup()

                pos_anim = QPropertyAnimation(self, b'pos')
                pos_anim.setEndValue(QPoint(self.pos().x(), self.pos().y() - delta))
                pos_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
                pos_anim.setDuration(self.anim_duration)

                size_anim = QPropertyAnimation(self, b"size")
                size_anim.setEndValue(QSize(self.width(), self.height() + delta))
                size_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
                size_anim.setDuration(self.anim_duration)

                self.animation.addAnimation(pos_anim)
                self.animation.addAnimation(size_anim)

                self.animation.start()

            elif self.stretch_direction == 'd':
                delta = e.globalPosition().y() - (self.height() + self.pos().y())

                self.size_anim = QPropertyAnimation(self, b"size")
                self.size_anim.setEndValue(QSize(self.width(), self.height() + delta))
                self.size_anim.setEasingCurve(QEasingCurve.Type.OutExpo)
                self.size_anim.setDuration(self.anim_duration)
                self.size_anim.start()

    def check_corners(self, pos: QPoint):
        margin = 6
        w = self.width()
        h = self.height()
        x = pos.x()
        y = pos.y()

        # If outside window bounds entirely
        if x < 0 or x > w or y < 0 or y > h:
            if not self.anchor:
                self.stretch_direction = None
                self.unsetCursor()
            return

        # If over title bar control buttons (top right), don't treat as resize edge
        if hasattr(self, 'window_frame') and y < self.window_frame.height() and x > w - 80:
            if not self.anchor:
                self.stretch_direction = None
                self.unsetCursor()
            return

        on_left = (0 <= x <= margin)
        on_right = (w - margin <= x <= w)
        on_top = (0 <= y <= margin)
        on_bottom = (h - margin <= y <= h)

        if on_left:
            if not self.anchor:
                self.stretch_direction = 'l'
                self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif on_right:
            if not self.anchor:
                self.stretch_direction = 'r'
                self.setCursor(Qt.CursorShape.SizeHorCursor)
        elif on_top:
            if not self.anchor:
                self.stretch_direction = 'u'
                self.setCursor(Qt.CursorShape.SizeVerCursor)
        elif on_bottom:
            if not self.anchor:
                self.stretch_direction = 'd'
                self.setCursor(Qt.CursorShape.SizeVerCursor)
        else:
            if not self.anchor:
                self.stretch_direction = None
                self.unsetCursor()

    def paintEvent(self, event: QtGui.QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHints(QPainter.Antialiasing)

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(BG))

        painter.drawRoundedRect(QRect(0, 0, self.width(), self.height()), 10, 10)


class ModernTabWidget(QTabWidget):
    animation_starting = Signal()
    animation_finished = Signal()

    def __init__(self, animation_disabled=False):
        super().__init__()
        self.setDocumentMode(True)
        self.tabBar().setExpanding(True)
        self.tabBar().setDrawBase(False)
        self.tabBar().setCursor(Qt.CursorShape.PointingHandCursor)

        if not animation_disabled:
            self.enable_animation()

    def enable_animation(self):
        self.currentChanged.connect(self.fade_in)

    def fade_in(self):
        self.animation_starting.emit()
        widget = self.currentWidget()

        opacity = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(opacity)

        # Defining this variable in the __init__ call will cause bugs, so I defined it here
        self.animation = QParallelAnimationGroup()

        fade_in_anim = QPropertyAnimation(opacity, b'opacity')
        fade_in_anim.setDuration(500)
        fade_in_anim.setStartValue(0)
        fade_in_anim.setEndValue(1)
        fade_in_anim.setEasingCurve(QEasingCurve.InBack)

        slide_anim = QPropertyAnimation(widget, b'pos')
        slide_anim.setDuration(500)
        slide_anim.setStartValue(QPoint(widget.x(), self.height()))
        slide_anim.setEndValue(QPoint(widget.x(), 0))
        slide_anim.setEasingCurve(QEasingCurve.OutCurve)

        self.animation.addAnimation(fade_in_anim)
        self.animation.addAnimation(slide_anim)
        self.animation.start()

        self.animation.finished.connect(lambda: widget.setGraphicsEffect(None))
        self.animation.finished.connect(self.animation_finished.emit)


class CustomSystemTrayIcon(QSystemTrayIcon):

    def __init__(self, icon, parent=None):
        super().__init__(icon, parent)
        menu = QMenu(parent)

        menu.addAction("Exit")
        menu.triggered.connect(lambda: sys.exit(1))

        self.setContextMenu(menu)
        self.activated.connect(lambda i: self.activated(i))

    def activated(self, reason):

        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.parent().setVisible(not self.parent().isVisible())