from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QGraphicsOpacityEffect
from PySide6.QtCore import Qt, Signal, QEvent, QPointF, QRectF, QVariantAnimation, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QPainter, QColor, QPen

from Modules.Utils import ACCENT, HIGHLIGHT, RED, RED_DARK

CIRCLE_DIAMETER = 270


class AdhanOverlay(QWidget):
    """Dimmed overlay with a pulsing circle that shows the calling prayer and a round stop button."""

    stop_requested = Signal()

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        self.hide()

        self.pulse = 0.0

        # Components
        self.caption_lb = QLabel('ADHAN')
        self.caption_lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.caption_lb.setStyleSheet('color: rgba(255, 255, 255, 0.75); font-size: 11px; font-weight: 700;'
                                      'letter-spacing: 2px; background: transparent;')

        self.prayer_lb = QLabel()
        self.prayer_lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.prayer_lb.setStyleSheet('color: #ffffff; font-size: 30px; font-weight: 600; background: transparent;')

        self.caller_lb = QLabel()
        self.caller_lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.caller_lb.setWordWrap(True)
        self.caller_lb.setFixedWidth(CIRCLE_DIAMETER - 70)
        self.caller_lb.setStyleSheet('color: rgba(255, 255, 255, 0.85); font-size: 12px; background: transparent;')

        self.stop_btn = QPushButton('')  # Segoe MDL2 "Stop" glyph
        self.stop_btn.setFixedSize(68, 68)
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setToolTip('Stop Adhan')
        self.stop_btn.setStyleSheet(f'''
            QPushButton {{
                background: {RED};
                color: #ffffff;
                border: 3px solid rgba(255, 255, 255, 0.85);
                border-radius: 34px;
                font-family: "Segoe MDL2 Assets";
                font-size: 20px;
            }}
            QPushButton:hover {{ background: {RED_DARK}; }}
            QPushButton:pressed {{ background: #ac2925; }}
        ''')

        self.stop_lb = QLabel('Stop')
        self.stop_lb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stop_lb.setStyleSheet('color: rgba(255, 255, 255, 0.85); font-size: 11px; font-weight: 600; background: transparent;')

        # Assembly
        body = QVBoxLayout(self)
        body.setSpacing(2)
        body.addStretch(1)
        body.addWidget(self.caption_lb, alignment=Qt.AlignmentFlag.AlignCenter)
        body.addWidget(self.prayer_lb, alignment=Qt.AlignmentFlag.AlignCenter)
        body.addWidget(self.caller_lb, alignment=Qt.AlignmentFlag.AlignCenter)
        body.addSpacing(12)
        body.addWidget(self.stop_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        body.addWidget(self.stop_lb, alignment=Qt.AlignmentFlag.AlignCenter)
        body.addStretch(1)

        # Animations
        self.pulse_anim = QVariantAnimation(self)
        self.pulse_anim.setStartValue(0.0)
        self.pulse_anim.setEndValue(1.0)
        self.pulse_anim.setDuration(2200)
        self.pulse_anim.setLoopCount(-1)
        self.pulse_anim.valueChanged.connect(self._on_pulse)

        self.opacity = QGraphicsOpacityEffect(self)
        self.opacity.setOpacity(1.0)
        self.setGraphicsEffect(self.opacity)

        self.fade_anim = QPropertyAnimation(self.opacity, b'opacity', self)
        self.fade_anim.setDuration(250)
        self.fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.fade_anim.finished.connect(self._on_fade_finished)

        # Functionality
        self.stop_btn.clicked.connect(self.stop_requested.emit)
        parent.installEventFilter(self)

    def show_adhan(self, prayer, caller):
        self.prayer_lb.setText(prayer)
        self.caller_lb.setText(caller)
        self.setGeometry(self.parent().rect())
        self.raise_()

        if not self.isVisible() or self.fade_anim.endValue() == 0.0:
            self.fade_anim.stop()
            self.opacity.setOpacity(0.0)
            self.show()
            self.fade_anim.setStartValue(0.0)
            self.fade_anim.setEndValue(1.0)
            self.fade_anim.start()

        self.pulse_anim.start()

    def dismiss(self):
        if not self.isVisible() or self.fade_anim.endValue() == 0.0:
            return

        self.fade_anim.stop()
        self.fade_anim.setStartValue(self.opacity.opacity())
        self.fade_anim.setEndValue(0.0)
        self.fade_anim.start()

    def _on_fade_finished(self):
        if self.fade_anim.endValue() == 0.0:
            self.pulse_anim.stop()
            self.hide()

    def _on_pulse(self, value):
        self.pulse = value
        self.update()

    def eventFilter(self, watched, event):
        if watched is self.parent() and event.type() == QEvent.Type.Resize:
            self.setGeometry(self.parent().rect())
        return False

    def mousePressEvent(self, event):
        event.accept()  # Block clicks reaching the app underneath

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Dim backdrop; extend above the top edge so only the bottom corners round, matching the window
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(20, 24, 32, 175))
        p.drawRoundedRect(QRectF(0, -12, self.width(), self.height() + 12), 10, 10)

        center = QPointF(self.width() / 2, self.height() / 2)
        radius = CIRCLE_DIAMETER / 2
        accent = QColor(ACCENT)

        # Two staggered rings expanding outward and fading
        for offset in (0.0, 0.5):
            t = (self.pulse + offset) % 1.0
            ring = QColor(HIGHLIGHT)
            ring.setAlphaF(0.8 * (1 - t))
            p.setPen(QPen(ring, 3))
            p.setBrush(Qt.BrushStyle.NoBrush)
            r = radius + 6 + t * 34
            p.drawEllipse(center, r, r)

        # Main circle
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(accent)
        p.drawEllipse(center, radius, radius)

        # Subtle inner ring for depth without gradients
        inner = QColor(255, 255, 255, 30)
        p.setPen(QPen(inner, 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QRectF(center.x() - radius + 10, center.y() - radius + 10, (radius - 10) * 2, (radius - 10) * 2))
