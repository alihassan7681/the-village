# widgets/app_icons.py
"""Simple drawn icons — render cleanly on Windows (no emoji)."""

from PyQt5.QtGui import QIcon, QPixmap, QPainter, QPen, QColor, QBrush, QPolygonF
from PyQt5.QtCore import Qt, QSize, QPointF
from PyQt5.QtWidgets import QStyle, QApplication


def icon_size():
    return QSize(26, 26)


def _pix(name, color="#f97316", size=26):
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    
    s = size
    m = s // 6
    if m < 3:
        m = 3
    
    c = QColor(color)
    is_mono = (color.lower() in ("#ffffff", "white"))

    if not is_mono:
        # Beautiful website-style soft glowing background plate
        bg_color = QColor(color)
        bg_color.setAlpha(28) # ~11% opacity
        p.setBrush(QBrush(bg_color))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(1, 1, s - 2, s - 2, s // 4, s // 4)

    # If it is a monochrome call, we set a default pen and draw outlines
    if is_mono:
        pen = QPen(c, 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        
        if name == "dashboard":
            half = (s - m * 2 - 2) // 2
            for row in range(2):
                for col in range(2):
                    x = m + col * (half + 2)
                    y = m + row * (half + 2)
                    p.drawRoundedRect(x, y, half, half, 2, 2)
        elif name == "menu":
            for i in range(3):
                y = m + 4 + i * 6
                p.drawLine(m + 2, y, s - m - 2, y)
        elif name == "orders":
            p.drawRoundedRect(m + 2, m, s - m * 2 - 4, s - m - 2, 3, 3)
            for i in range(3):
                y = m + 8 + i * 5
                p.drawLine(m + 6, y, s - m - 6, y)
        elif name == "billing":
            p.drawLine(s // 2, m + 2, s // 2, s - m - 2)
            p.drawLine(m + 4, m + 8, s - m - 4, m + 8)
            p.drawLine(m + 5, s - m - 4, s - m - 5, s - m - 4)
            p.drawLine(m + 4, m + 8, m + 5, s - m - 4)
            p.drawLine(s - m - 4, m + 8, s - m - 5, s - m - 4)
        elif name == "inventory":
            p.drawLine(s // 2, m, m + 3, m + 8)
            p.drawLine(s // 2, m, s - m - 3, m + 8)
            p.drawLine(m + 3, m + 8, m + 3, s - m - 2)
            p.drawLine(s - m - 3, m + 8, s - m - 3, s - m - 2)
            p.drawLine(m + 3, s - m - 2, s - m - 3, s - m - 2)
        elif name == "daily_report":
            p.drawRoundedRect(m + 2, m + 2, s - m * 2 - 4, s - m - 2, 3, 3)
            p.drawLine(m + 2, m + 10, s - m - 2, m + 10)
            p.setBrush(QBrush(c))
            p.drawEllipse(QPointF(s // 2, m + 16), 2.5, 2.5)
        elif name == "records":
            p.drawLine(m + 4, m + 4, s // 2, m + 2)
            p.drawLine(s // 2, m + 2, s - m - 4, m + 4)
            p.drawRoundedRect(m + 3, m + 4, s - m * 2 - 6, s - m - 6, 2, 2)
        elif name == "analytics":
            pts = QPolygonF([
                QPointF(m + 2, s - m - 3),
                QPointF(m + 8, s - m - 10),
                QPointF(m + 14, s - m - 6),
                QPointF(s - m - 2, m + 5),
            ])
            p.drawPolyline(pts)
        elif name == "customers":
            p.drawEllipse(m + 7, m + 2, s - m * 2 - 14, 8)
            p.drawArc(m + 4, m + 10, s - m * 2 - 8, 12, 0, -180 * 16)
        elif name == "reservations":
            p.drawRoundedRect(m + 2, m + 4, s - m * 2 - 4, s - m - 6, 3, 3)
            p.drawLine(m + 2, m + 12, s - m - 2, m + 12)
            p.setBrush(QBrush(c))
            for cx in (m + 8, m + 14, s - m - 8):
                p.drawEllipse(QPointF(cx, m + 18), 2, 2)
        elif name == "staff":
            p.drawRoundedRect(m + 4, m + 3, s - m * 2 - 8, s - m - 5, 3, 3)
            p.drawEllipse(QPointF(s // 2, m + 10), 4, 4)
            p.drawLine(m + 8, m + 18, s - m - 8, m + 18)
        elif name == "expenses":
            p.drawLine(s // 2, m + 2, s // 2, s - m - 2)
            p.drawLine(s // 2, s - m - 4, m + 5, s // 2 + 2)
            p.drawLine(s // 2, s - m - 4, s - m - 5, s // 2 + 2)
        elif name == "menu_toggle":
            for i in range(3):
                y = m + 3 + i * 7
                p.drawLine(m + 2, y, s - m - 2, y)
        elif name == "edit":
            p.drawLine(m + 6, s - m - 4, s - m - 4, m + 6)
            p.drawLine(s - m - 8, m + 4, s - m - 4, m + 8)
            p.drawLine(s - m - 8, m + 4, s - m - 12, m + 8)
        elif name == "receipt":
            p.drawRoundedRect(m + 4, m + 2, s - m * 2 - 8, s - m - 4, 2, 2)
            for i in range(3):
                y = m + 8 + i * 5
                p.drawLine(m + 7, y, s - m - 7, y)
        elif name == "delete":
            p.drawLine(m + 7, m + 6, s - m - 7, m + 6)
            p.drawRoundedRect(m + 6, m + 6, s - m * 2 - 12, s - m - 10, 2, 2)
            p.drawLine(m + 10, m + 8, m + 10, s - m - 6)
            p.drawLine(s - m - 10, m + 8, s - m - 10, s - m - 6)
        elif name == "check":
            p.drawLine(m + 4, s // 2, m + 10, s - m - 4)
            p.drawLine(m + 10, s - m - 4, s - m - 3, m + 5)
        elif name == "clear" or name == "remove":
            p.drawLine(m + 5, m + 5, s - m - 5, s - m - 5)
            p.drawLine(s - m - 5, m + 5, m + 5, s - m - 5)
        else:
            p.drawEllipse(m + 3, m + 3, s - m * 2 - 6, s - m * 2 - 6)

    # Otherwise, it's colorful flat design icons!
    else:
        p.setPen(Qt.NoPen)
        p.setBrush(Qt.NoBrush)

        if name == "dashboard":
            half = (s - m * 2 - 2) // 2
            colors = ["#6366f1", "#06b6d4", "#10b981", "#fbbf24"]
            for i, c_str in enumerate(colors):
                col = i % 2
                row = i // 2
                x = m + col * (half + 2)
                y = m + row * (half + 2)
                p.setBrush(QBrush(QColor(c_str)))
                p.drawRoundedRect(x, y, half, half, half * 0.35, half * 0.35)

        elif name == "menu":
            w, h = s - m * 2, s - m * 2
            p.setBrush(QBrush(QColor("#f97316")))
            p.drawChord(m, m + 1, w, h // 2, 0, 180 * 16)
            p.setBrush(QBrush(QColor("#22c55e")))
            p.drawRoundedRect(m - 1, m + h // 2, w + 2, 2, 1.0, 1.0)
            p.setBrush(QBrush(QColor("#f59e0b")))
            cheese_pts = QPolygonF([
                QPointF(m, m + h // 2 + 2),
                QPointF(m + w, m + h // 2 + 2),
                QPointF(m + w - 2, m + h // 2 + 5),
                QPointF(m + 2, m + h // 2 + 5),
            ])
            p.drawPolygon(cheese_pts)
            p.setBrush(QBrush(QColor("#78350f")))
            p.drawRoundedRect(m + 1, m + h // 2 + 4, w - 2, 3, 1.5, 1.5)
            p.setBrush(QBrush(QColor("#d97706")))
            p.drawRoundedRect(m + 1, m + h // 2 + 7, w - 2, 3, 1, 1)

        elif name == "orders":
            p.setBrush(QBrush(QColor("#b45309")))
            p.drawRoundedRect(m + 2, m, s - m * 2 - 4, s - m * 2, 2.0, 2.0)
            p.setBrush(QBrush(QColor("#ffffff")))
            p.drawRect(m + 4, m + 4, s - m * 2 - 8, s - m * 2 - 6)
            p.setBrush(QBrush(QColor("#64748b")))
            p.drawRoundedRect(s // 2 - 4, m - 1, 8, 3, 1, 1)
            p.setPen(QPen(QColor("#22c55e"), 1.8))
            p.drawLine(m + 6, m + 8, m + 8, m + 10)
            p.drawLine(m + 8, m + 10, m + 12, m + 6)
            p.setPen(QPen(QColor("#3b82f6"), 1.8))
            p.drawLine(m + 6, m + 13, s - m - 6, m + 13)
            p.setPen(QPen(QColor("#94a3b8"), 1.8))
            p.drawLine(m + 6, m + 17, s - m - 8, m + 17)

        elif name == "billing":
            p.setBrush(QBrush(QColor("#312e81")))
            p.drawRoundedRect(m, m + 2, s - m * 2, s - m * 2 - 4, 3, 3)
            p.setBrush(QBrush(QColor("#3b82f6")))
            p.drawRoundedRect(m + 1, m + 3, s - m * 2 - 2, s - m * 2 - 6, 3, 3)
            p.setBrush(QBrush(QColor("#fbbf24")))
            p.drawRoundedRect(m + 3, m + 6, s // 5, s // 7, 1, 1)
            p.setBrush(QBrush(QColor("#93c5fd")))
            p.drawRect(m + 3, s - m - 8, s - m * 2 - 6, 2)

        elif name == "inventory":
            p.setBrush(QBrush(QColor("#a78bfa")))
            top_pts = QPolygonF([
                QPointF(s // 2, m),
                QPointF(s - m - 1, m + s // 6),
                QPointF(s // 2, m + s // 3),
                QPointF(m + 1, m + s // 6),
            ])
            p.drawPolygon(top_pts)
            p.setBrush(QBrush(QColor("#8b5cf6")))
            left_pts = QPolygonF([
                QPointF(m + 1, m + s // 6),
                QPointF(s // 2, m + s // 3),
                QPointF(s // 2, s - m),
                QPointF(m + 1, s - m - s // 6),
            ])
            p.drawPolygon(left_pts)
            p.setBrush(QBrush(QColor("#6d28d9")))
            right_pts = QPolygonF([
                QPointF(s - m - 1, m + s // 6),
                QPointF(s // 2, m + s // 3),
                QPointF(s // 2, s - m),
                QPointF(s - m - 1, s - m - s // 6),
            ])
            p.drawPolygon(right_pts)

        elif name == "daily_report":
            p.setBrush(QBrush(QColor("#cbd5e1")))
            p.drawRoundedRect(m + 1, m + 2, s - m * 2 - 2, s - m * 2 - 2, 3, 3)
            p.setBrush(QBrush(QColor("#ffffff")))
            p.drawRoundedRect(m + 1, m + 5, s - m * 2 - 2, s - m * 2 - 5, 2, 2)
            p.setBrush(QBrush(QColor("#ef4444")))
            p.drawRoundedRect(m + 1, m + 2, s - m * 2 - 2, s // 5, 2, 2)
            p.setBrush(QBrush(QColor("#3b82f6")))
            p.drawEllipse(QPointF(m + s // 5, m + s // 2), 2, 2)
            p.setBrush(QBrush(QColor("#10b981")))
            p.drawEllipse(QPointF(m + 2 * s // 5, m + s // 2), 2, 2)
            p.setBrush(QBrush(QColor("#f59e0b")))
            p.drawEllipse(QPointF(m + 3 * s // 5, m + s // 2), 2, 2)
            p.setBrush(QBrush(QColor("#ef4444")))
            p.drawEllipse(QPointF(s - m - 4, s - m - 4), 2.5, 2.5)

        elif name == "records":
            colors = ["#06b6d4", "#3b82f6", "#6366f1"]
            for i, c_str in enumerate(colors):
                y_offset = m + i * (s // 5)
                p.setBrush(QBrush(QColor(c_str)))
                p.drawRoundedRect(m + 2, y_offset + 1, s - m * 2 - 4, s // 6, s // 12, s // 12)
                p.setBrush(QBrush(QColor("#ffffff")))
                p.setOpacity(0.35)
                p.drawEllipse(QPointF(s // 2, y_offset + 2), (s - m * 2 - 4) // 2, s // 16)
                p.setOpacity(1.0)

        elif name == "analytics":
            p.setBrush(QBrush(QColor(color)))
            p.setOpacity(0.2)
            fill_pts = QPolygonF([
                QPointF(m + 1, s - m - 1),
                QPointF(m + 1, s // 2 + 2),
                QPointF(s // 2, m + 4),
                QPointF(s - m - 1, m + 1),
                QPointF(s - m - 1, s - m - 1),
            ])
            p.drawPolygon(fill_pts)
            p.setOpacity(1.0)
            pen = QPen(QColor(color), 2.5)
            p.setPen(pen)
            p.drawLine(m + 1, s // 2 + 2, s // 2, m + 4)
            p.drawLine(s // 2, m + 4, s - m - 1, m + 1)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor("#eab308")))
            p.drawEllipse(QPointF(s // 2, m + 4), 3, 3)
            p.setBrush(QBrush(QColor("#ef4444")))
            p.drawEllipse(QPointF(s - m - 1, m + 1), 3, 3)

        elif name == "customers":
            p.setBrush(QBrush(QColor("#cbd5e1")))
            p.drawEllipse(s // 2 + 2, m + 1, s // 4, s // 4)
            p.setBrush(QBrush(QColor("#f97316")))
            p.drawChord(s // 2 - 2, m + 1 + s // 5, s // 2, s // 2, 0, 180 * 16)
            p.setBrush(QBrush(QColor("#94a3b8")))
            p.drawEllipse(m + 1, m + s // 6, int(s // 3.5), int(s // 3.5))
            p.setBrush(QBrush(QColor("#3b82f6")))
            p.drawChord(m - 2, m + s // 6 + s // 6, int(s // 1.5), int(s // 1.5), 0, 180 * 16)

        elif name == "reservations":
            p.setBrush(QBrush(QColor("#64748b")))
            p.drawRoundedRect(m + 1, m + 4, 3, s - m * 2 - 5, 1, 1)
            p.drawRoundedRect(s - m - 4, m + 4, 3, s - m * 2 - 5, 1, 1)
            p.setBrush(QBrush(QColor("#92400e")))
            p.drawRoundedRect(m + 3, m + 6, s - m * 2 - 6, s // 5, 2, 2)
            p.setBrush(QBrush(QColor("#475569")))
            p.drawRect(m + 5, m + 6 + s // 5, 2, s - m * 2 - 7 - s // 5)
            p.drawRect(s - m - 7, m + 6 + s // 5, 2, s - m * 2 - 7 - s // 5)
            p.setBrush(QBrush(QColor("#10b981")))
            p.drawEllipse(QPointF(s // 2, m + 7 + s // 10), 3, 3)

        elif name == "staff":
            p.setBrush(QBrush(QColor("#1e3a8a")))
            p.drawChord(m, s // 2, s - m * 2, s - m * 2, 0, 180 * 16)
            p.setBrush(QBrush(QColor("#fed7aa")))
            p.drawEllipse(s // 2 - s // 5, m + 2, 2 * (s // 5), 2 * (s // 5))
            p.setBrush(QBrush(QColor("#1e293b")))
            p.drawChord(s // 2 - s // 5, m + 1, 2 * (s // 5), s // 4, 0, 180 * 16)
            p.setBrush(QBrush(QColor("#ef4444")))
            tie_w = s // 12
            tie_h = s // 4
            tie_pts = QPolygonF([
                QPointF(s // 2, s // 2),
                QPointF(s // 2 - tie_w, s // 2 + tie_h // 2),
                QPointF(s // 2, s // 2 + tie_h),
                QPointF(s // 2 + tie_w, s // 2 + tie_h // 2),
            ])
            p.drawPolygon(tie_pts)

        elif name == "expenses":
            p.setBrush(QBrush(QColor("#10b981")))
            p.drawRoundedRect(m + 4, m + 1, s - m * 2 - 8, s // 5, 1, 1)
            p.setBrush(QBrush(QColor("#78350f")))
            p.drawRoundedRect(m + 2, m + s // 6, s - m * 2 - 4, s - m * 2 - s // 6, 3, 3)
            p.setBrush(QBrush(QColor("#92400e")))
            p.drawRoundedRect(s - m - 6, m + s // 6 + 3, 4, s // 5, 1, 1)
            p.setBrush(QBrush(QColor("#fbbf24")))
            p.drawEllipse(QPointF(s - m - 4, m + s // 6 + 3 + s // 10), 1.5, 1.5)

        elif name == "menu_toggle":
            colors = ["#3b82f6", "#10b981", "#ef4444"]
            for i, c_str in enumerate(colors):
                y = m + 3 + i * (s // 5)
                p.setBrush(QBrush(QColor(c_str)))
                p.drawRoundedRect(m + 2, y, s - m * 2 - 4, int(s // 10 + 0.5), 1.0, 1.0)

        elif name == "edit":
            p.setBrush(QBrush(QColor("#fbbf24")))
            body_pts = QPolygonF([
                QPointF(m + 3, s - m - 5),
                QPointF(s - m - 5, m + 3),
                QPointF(s - m - 2, m + 6),
                QPointF(m + 6, s - m - 2),
            ])
            p.drawPolygon(body_pts)
            p.setBrush(QBrush(QColor("#f43f5e")))
            p.drawEllipse(QPointF(s - m - 3.5, m + 4.5), 2.5, 2.5)
            p.setBrush(QBrush(QColor("#78350f")))
            tip_pts = QPolygonF([
                QPointF(m + 3, s - m - 5),
                QPointF(m + 6, s - m - 2),
                QPointF(m + 1, s - m - 1),
            ])
            p.drawPolygon(tip_pts)

        elif name == "receipt":
            p.setBrush(QBrush(QColor("#ffffff")))
            p.drawRoundedRect(m + 2, m + 1, s - m * 2 - 4, s - m * 2, 1.5, 1.5)
            p.setPen(QPen(QColor("#94a3b8"), 1))
            p.drawLine(m + 4, m + 4, s - m - 4, m + 4)
            p.setPen(QPen(QColor("#3b82f6"), 1.8))
            for i in range(3):
                y = m + 8 + i * (s // 6)
                p.drawLine(m + 4, y, s - m - 6, y)

        elif name == "delete":
            p.setBrush(QBrush(QColor("#ef4444")))
            p.drawRoundedRect(m + 4, m + 6, s - m * 2 - 8, s - m * 2 - 6, 2, 2)
            p.setBrush(QBrush(QColor("#475569")))
            p.drawRoundedRect(m + 2, m + 3, s - m * 2 - 4, 3, 1, 1)
            p.drawRect(s // 2 - 2, m + 1, 4, 2)
            p.setPen(QPen(QColor("#ffffff"), 1))
            p.drawLine(s // 2 - 2, m + 8, s // 2 - 2, s - m - 3)
            p.drawLine(s // 2 + 2, m + 8, s // 2 + 2, s - m - 3)

        elif name == "check":
            pen = QPen(QColor("#22c55e"), 3.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            p.setPen(pen)
            p.drawLine(m + 2, s // 2 + 1, s // 2 - 1, s - m - 2)
            p.drawLine(s // 2 - 1, s - m - 2, s - m - 1, m + 4)

        elif name == "clear" or name == "remove":
            pen = QPen(QColor("#ef4444"), 3.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            p.setPen(pen)
            p.drawLine(m + 3, m + 3, s - m - 3, s - m - 3)
            p.drawLine(s - m - 3, m + 3, m + 3, s - m - 3)

        else:
            p.setBrush(QBrush(c))
            p.drawEllipse(m + 3, m + 3, s - m * 2 - 6, s - m * 2 - 6)

    p.end()
    return QIcon(pix)


def app_icon(name, color="#94a3b8"):
    return _pix(name, color)


def app_icon_white(name):
    return _pix(name, "#ffffff")


def action_icon(name, bg_color, icon_color="#ffffff", size=22):
    """Colorful rounded icon badge for action buttons."""
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    bg = QColor(bg_color)
    p.setBrush(QBrush(bg))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(1, 1, size - 2, size - 2, size // 3, size // 3)
    p.end()
    inner = _pix(name, icon_color, size - 8)
    combined = QPixmap(size, size)
    combined.fill(Qt.transparent)
    cp = QPainter(combined)
    cp.setRenderHint(QPainter.Antialiasing)
    cp.setBrush(QBrush(bg))
    cp.setPen(Qt.NoPen)
    cp.drawRoundedRect(1, 1, size - 2, size - 2, size // 3, size // 3)
    cp.drawPixmap(4, 4, inner.pixmap(size - 8, size - 8))
    cp.end()
    return QIcon(combined)


def btn_icon_size():
    return QSize(20, 20)


def standard_icon(sp):
    app = QApplication.instance()
    if app:
        return app.style().standardIcon(sp)
    return QIcon()
