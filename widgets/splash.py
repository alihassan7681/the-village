# widgets/splash.py

import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QApplication, QGraphicsDropShadowEffect
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QPixmap, QColor, QFont


class TechWaveSplashScreen(QWidget):
    """A gorgeous, premium, dark-themed splash screen for Tech Wave Software House."""

    def __init__(self):
        super().__init__()
        # Frameless, stay on top, translucent background
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(520, 380)
        self.progress = 0
        self._build()
        self._center()

        # Update progress bar smoothly
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_progress)
        self.timer.start(25)  # 2.5 seconds total loading time (100 * 25ms)

    def _build(self):
        # Premium dark container card
        container = QWidget(self)
        container.setFixedSize(self.width(), self.height())
        container.setStyleSheet("""
            QWidget {
                background-color: #0b0f19;
                border: 2px solid #2563eb;
                border-radius: 24px;
            }
        """)

        # Drop shadow for floaty feel
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(36)
        shadow.setColor(QColor(0, 0, 0, 180))
        shadow.setOffset(0, 6)
        container.setGraphicsEffect(shadow)

        lay = QVBoxLayout(container)
        lay.setContentsMargins(40, 45, 40, 35)
        lay.setAlignment(Qt.AlignCenter)
        lay.setSpacing(14)

        # ── Software House Logo ──
        logo_lbl = QLabel()
        logo_lbl.setFixedSize(160, 90)
        logo_lbl.setAlignment(Qt.AlignCenter)
        logo_lbl.setStyleSheet("background: transparent; border: none;")

        from utils.paths import get_resource_path
        logo_path = get_resource_path(os.path.join("assets", "software_house_logo.jpg"))

        if os.path.exists(logo_path):
            pix = QPixmap(logo_path)
            logo_lbl.setPixmap(pix.scaled(160, 90, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            logo_lbl.setText("🌊")
            logo_lbl.setStyleSheet("font-size: 48px; color: #2563eb; background: transparent;")
        lay.addWidget(logo_lbl, alignment=Qt.AlignCenter)

        # ── Title ──
        title = QLabel("Tech Wave Software House")
        title.setStyleSheet("""
            font-size: 26px;
            font-weight: bold;
            color: #ffffff;
            font-family: 'Segoe UI', Arial;
            background: transparent;
            border: none;
        """)
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)

        # ── Subtitle ──
        sub = QLabel("Crafting Premium Digital Solutions")
        sub.setStyleSheet("""
            font-size: 13px;
            color: #64748b;
            font-family: 'Segoe UI', Arial;
            background: transparent;
            border: none;
            margin-bottom: 15px;
        """)
        sub.setAlignment(Qt.AlignCenter)
        lay.addWidget(sub)

        lay.addStretch()

        # ── Loading Status Label ──
        self.status_lbl = QLabel("Initializing Tech Wave modules...")
        self.status_lbl.setStyleSheet("""
            font-size: 11px;
            color: #94a3b8;
            font-family: 'Segoe UI', Arial;
            background: transparent;
            border: none;
        """)
        self.status_lbl.setAlignment(Qt.AlignCenter)
        lay.addWidget(self.status_lbl)

        # ── Modern Thin Progress Bar ──
        self.pbar = QProgressBar()
        self.pbar.setFixedHeight(5)
        self.pbar.setTextVisible(False)
        self.pbar.setStyleSheet("""
            QProgressBar {
                background-color: #1e293b;
                border: none;
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background-color: #2563eb;
                border-radius: 2px;
            }
        """)
        self.pbar.setValue(0)
        lay.addWidget(self.pbar)

    def _center(self):
        desktop = QApplication.instance().desktop()
        geom = desktop.availableGeometry()
        x = (geom.width() - self.width()) // 2
        y = (geom.height() - self.height()) // 2
        self.move(x, y)

    def _update_progress(self):
        self.progress += 1
        self.pbar.setValue(self.progress)

        # Dynamic loading state texts
        if self.progress == 15:
            self.status_lbl.setText("Establishing secure local SQLite database connection...")
        elif self.progress == 35:
            self.status_lbl.setText("Loading high-contrast luxury UI theme systems...")
        elif self.progress == 55:
            self.status_lbl.setText("Activating background thread for local Mobile Ordering Server...")
        elif self.progress == 75:
            self.status_lbl.setText("Configuring receipt templates with custom chef logos & payment QRs...")
        elif self.progress == 92:
            self.status_lbl.setText("Syncing widgets and rendering dashboard UI statistics...")
        elif self.progress >= 100:
            self.timer.stop()
