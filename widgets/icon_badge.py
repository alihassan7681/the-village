# widgets/icon_badge.py

from PyQt5.QtWidgets import QLabel, QSizePolicy
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap, QPainter, QColor, QIcon
from PyQt5.QtCore import QSize


class IconBadge(QLabel):
    """Colored letter badge — renders reliably on all systems (no emoji)."""

    def __init__(self, letter, color, size=36, parent=None):
        super().__init__(parent)
        self.letter = letter.upper()[:2]
        self.color = color
        self.badge_size = size
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setStyleSheet(f"""
            QLabel {{
                background: {color}28;
                color: {color};
                border: 1.5px solid {color}55;
                border-radius: {size // 4}px;
                font-weight: bold;
                font-size: {max(11, size // 2 - 2)}px;
                font-family: 'Segoe UI';
            }}
        """)
        self.setText(self.letter)


def nav_icon(letter, color, size=28):
    """Build a QIcon pixmap for sidebar / toolbar buttons."""
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    bg = QColor(color)
    bg.setAlpha(40)
    p.setBrush(bg)
    p.setPen(QColor(color))
    p.drawRoundedRect(1, 1, size - 2, size - 2, size // 4, size // 4)
    p.setPen(QColor(color))
    font = QFont("Segoe UI", max(9, size // 3), QFont.Bold)
    p.setFont(font)
    p.drawText(pix.rect(), Qt.AlignCenter, letter.upper()[:1])
    p.end()
    return QIcon(pix)


def nav_icon_size():
    return QSize(28, 28)
