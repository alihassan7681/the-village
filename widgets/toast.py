# widgets/toast.py

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QApplication, QGraphicsDropShadowEffect
from PyQt5.QtCore import Qt, QPropertyAnimation, QPoint, QTimer, QEasingCurve
from PyQt5.QtGui import QColor, QFont
import config.theme as theme


class MobileOrderToast(QWidget):
    """Animated desktop notification that slides in when a mobile order arrives."""

    def __init__(self, order_info, on_view, parent=None):
        super().__init__(parent, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.order_info = order_info
        self.on_view = on_view
        self.setFixedSize(480, 190)
        self._build()
        self._play_sound()

    def _build(self):
        import config.theme as T

        # Main container with shadow
        container = QWidget(self)
        container.setFixedSize(self.width(), self.height())
        container.setStyleSheet(f"""
            QWidget {{
                background-color: {T.CARD};
                border: 2px solid {T.ACCENT};
                border-radius: 14px;
            }}
        """)

        # Drop shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(28)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 4)
        container.setGraphicsEffect(shadow)

        lay = QVBoxLayout(container)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(8)

        # ── Header row ──
        top = QHBoxLayout()
        icon = QLabel("📱")
        icon.setStyleSheet("font-size: 20px; background: transparent; border: none;")

        title = QLabel("New Mobile Order!")
        title.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {T.ACCENT}; background: transparent; border: none;")

        top.addWidget(icon)
        top.addWidget(title, 1)

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(22, 22)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                color: {T.SUBTEXT}; border: none; background: transparent;
                font-size: 14px; font-weight: bold; border-radius: 11px;
            }}
            QPushButton:hover {{ background: {T.CARD2}; color: {T.TEXT}; }}
        """)
        close_btn.clicked.connect(self.dismiss)
        top.addWidget(close_btn)
        lay.addLayout(top)

        # ── Description ──
        cust = self.order_info.get("customer", "Mobile Guest")
        total = self.order_info.get("total", 0)
        items_count = self.order_info.get("items_count", 0)
        order_id = self.order_info.get("id", "?")

        desc = QLabel(
            f'<b>{cust}</b> placed order <b>#{order_id}</b>'
            f'<br>{items_count} item{"s" if items_count != 1 else ""} · Total: <b>Rs {total:,.0f}</b>'
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"font-size: 13px; color: {T.TEXT}; background: transparent; border: none; line-height: 1.4;")
        lay.addWidget(desc)

        # ── Button row ──
        btns = QHBoxLayout()
        btns.addStretch()

        view_btn = QPushButton("📋 View Orders")
        view_btn.setCursor(Qt.PointingHandCursor)
        view_btn.setFixedSize(130, 30)
        view_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {T.ACCENT};
                color: {T.BTN_TEXT};
                border: none;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {T.ACCENT}dd; }}
        """)

        def handle_view():
            self.on_view(self.order_info)
            self.dismiss()

        view_btn.clicked.connect(handle_view)
        btns.addWidget(view_btn)
        lay.addLayout(btns)

        # ── Position at top-center of primary screen ──
        desktop = QApplication.instance().desktop()
        geom = desktop.availableGeometry()
        self.target_x = (geom.width() - self.width()) // 2
        self.target_y = 24

        # Start off-screen (above)
        self.move(self.target_x, -self.height() - 20)

        # Slide-down animation from top
        self.anim = QPropertyAnimation(self, b"pos")
        self.anim.setDuration(450)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.setStartValue(QPoint(self.target_x, -self.height() - 20))
        self.anim.setEndValue(QPoint(self.target_x, self.target_y))
        self.anim.start()

        # Auto-dismiss after 10 seconds
        self.auto_timer = QTimer(self)
        self.auto_timer.timeout.connect(self.dismiss)
        self.auto_timer.setSingleShot(True)
        self.auto_timer.start(10000)

    def _play_sound(self):
        """Play the Windows notification sound or beep as fallback."""
        try:
            import winsound
            winsound.PlaySound("SystemNotification", winsound.SND_ALIAS | winsound.SND_ASYNC)
        except Exception:
            try:
                QApplication.beep()
            except Exception:
                pass

    def dismiss(self):
        if hasattr(self, '_dismissing'):
            return
        self._dismissing = True

        desktop = QApplication.instance().desktop()
        geom = desktop.availableGeometry()

        self.dismiss_anim = QPropertyAnimation(self, b"pos")
        self.dismiss_anim.setDuration(300)
        self.dismiss_anim.setEasingCurve(QEasingCurve.InCubic)
        self.dismiss_anim.setStartValue(QPoint(self.target_x, self.target_y))
        self.dismiss_anim.setEndValue(QPoint(self.target_x, -self.height() - 20))
        self.dismiss_anim.finished.connect(self.close)
        self.dismiss_anim.finished.connect(self.deleteLater)
        self.dismiss_anim.start()
