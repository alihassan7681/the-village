# widgets/charts.py

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy
from PyQt5.QtCore import Qt, QRect, QPoint
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush, QPainterPath, QLinearGradient
import config.theme as theme

CHART_COLORS = [
    "#f97316", "#6366f1", "#22c55e", "#eab308",
    "#ef4444", "#06b6d4", "#ec4899", "#8b5cf6",
    "#14b8a6", "#f59e0b"
]


# ══════════════════════════════════════════════════════════════════
#  BASE CHART
# ══════════════════════════════════════════════════════════════════
class BaseChart(QWidget):
    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.title = title
        self.setMinimumHeight(260)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.apply_theme()

    def apply_theme(self):
        self.setStyleSheet(f"""
            background: {theme.CARD};
            border-radius: 14px;
            border: 1px solid {theme.BORDER};
        """)
        self.update()

    def draw_title(self, painter, rect):
        if not self.title:
            return
        painter.setPen(QColor(theme.TEXT))
        font = QFont("Segoe UI", 12, QFont.Bold)
        painter.setFont(font)
        painter.drawText(QRect(rect.x() + 16, rect.y() + 12, rect.width(), 28),
                         Qt.AlignLeft | Qt.AlignVCenter, self.title)

    def draw_no_data(self, painter, rect):
        painter.setPen(QColor(theme.SUBTEXT))
        font = QFont("Segoe UI", 11)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, "No data available")


# ══════════════════════════════════════════════════════════════════
#  BAR CHART
# ══════════════════════════════════════════════════════════════════
class BarChart(BaseChart):
    def __init__(self, title="", data=None, color=None, parent=None):
        super().__init__(title, parent)
        self.data = data or []
        self.color = color or theme.ACCENT

    def set_data(self, data, color=None):
        self.data = data
        if color:
            self.color = color
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()

        # Background
        path = QPainterPath()
        path.addRoundedRect(0, 0, rect.width(), rect.height(), 14, 14)
        painter.fillPath(path, QColor(theme.CARD))

        self.draw_title(painter, rect)

        if not self.data:
            self.draw_no_data(painter, rect)
            painter.end()
            return

        pad_l, pad_r, pad_t, pad_b = 40, 20, 50, 50
        chart_w = rect.width() - pad_l - pad_r
        chart_h = rect.height() - pad_t - pad_b

        max_val = max((d.get("revenue", d.get("value", 0)) for d in self.data), default=1)
        if max_val == 0:
            max_val = 1

        n = len(self.data)
        bar_w = max(8, int(chart_w / n * 0.55))
        gap = chart_w / n

        for i, d in enumerate(self.data):
            val = d.get("revenue", d.get("value", 0))
            label = d.get("date", d.get("label", str(i + 1)))
            bar_h = int((val / max_val) * chart_h)
            x = int(pad_l + i * gap + (gap - bar_w) / 2)
            y = pad_t + chart_h - bar_h

            # Gradient bar
            grad = QLinearGradient(x, y, x, y + bar_h)
            grad.setColorAt(0, QColor(self.color))
            grad.setColorAt(1, QColor(self.color + "66"))
            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.NoPen)
            bar_path = QPainterPath()
            bar_path.addRoundedRect(x, y, bar_w, bar_h, 4, 4)
            painter.fillPath(bar_path, QBrush(grad))

            # Value on top
            if val > 0:
                painter.setPen(QColor(theme.TEXT))
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                val_str = f"{int(val/1000)}k" if val >= 1000 else str(int(val))
                painter.drawText(
                    QRect(x - 10, y - 18, bar_w + 20, 16),
                    Qt.AlignCenter, val_str
                )

            # Label below
            painter.setPen(QColor(theme.SUBTEXT))
            painter.setFont(QFont("Segoe UI", 8))
            short_label = label[:5] if len(label) > 5 else label
            painter.drawText(
                QRect(x - 10, pad_t + chart_h + 8, bar_w + 20, 20),
                Qt.AlignCenter, short_label
            )

        # Y-axis line
        painter.setPen(QPen(QColor(theme.BORDER), 1))
        painter.drawLine(pad_l - 2, pad_t, pad_l - 2, pad_t + chart_h)
        painter.drawLine(pad_l - 2, pad_t + chart_h, rect.width() - pad_r, pad_t + chart_h)

        painter.end()


# ══════════════════════════════════════════════════════════════════
#  LINE CHART
# ══════════════════════════════════════════════════════════════════
class LineChart(BaseChart):
    def __init__(self, title="", data=None, color=None, parent=None):
        super().__init__(title, parent)
        self.data = data or []
        self.color = color or theme.ACCENT2

    def set_data(self, data, color=None):
        self.data = data
        if color:
            self.color = color
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()

        path = QPainterPath()
        path.addRoundedRect(0, 0, rect.width(), rect.height(), 14, 14)
        painter.fillPath(path, QColor(theme.CARD))

        self.draw_title(painter, rect)

        if not self.data or len(self.data) < 2:
            self.draw_no_data(painter, rect)
            painter.end()
            return

        pad_l, pad_r, pad_t, pad_b = 50, 20, 50, 50
        chart_w = rect.width() - pad_l - pad_r
        chart_h = rect.height() - pad_t - pad_b

        max_val = max((d.get("revenue", d.get("value", 0)) for d in self.data), default=1)
        if max_val == 0:
            max_val = 1

        n = len(self.data)
        points = []
        for i, d in enumerate(self.data):
            val = d.get("revenue", d.get("value", 0))
            x = int(pad_l + i * (chart_w / (n - 1)))
            y = int(pad_t + chart_h - (val / max_val) * chart_h)
            points.append((x, y, val, d.get("date", d.get("label", ""))))

        # Gradient fill under line
        fill_path = QPainterPath()
        fill_path.moveTo(points[0][0], pad_t + chart_h)
        for x, y, _, _ in points:
            fill_path.lineTo(x, y)
        fill_path.lineTo(points[-1][0], pad_t + chart_h)
        fill_path.closeSubpath()

        grad = QLinearGradient(0, pad_t, 0, pad_t + chart_h)
        grad.setColorAt(0, QColor(self.color + "55"))
        grad.setColorAt(1, QColor(self.color + "00"))
        painter.fillPath(fill_path, QBrush(grad))

        # Line
        line_path = QPainterPath()
        line_path.moveTo(points[0][0], points[0][1])
        for x, y, _, _ in points[1:]:
            line_path.lineTo(x, y)
        painter.setPen(QPen(QColor(self.color), 2, Qt.SolidLine, Qt.RoundCap))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(line_path)

        # Dots + labels
        for x, y, val, label in points:
            painter.setBrush(QBrush(QColor(self.color)))
            painter.setPen(QPen(QColor(theme.CARD), 2))
            painter.drawEllipse(QPoint(x, y), 5, 5)

            if val > 0:
                painter.setPen(QColor(theme.TEXT))
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                val_str = f"{int(val/1000)}k" if val >= 1000 else str(int(val))
                painter.drawText(QRect(x - 20, y - 22, 40, 16), Qt.AlignCenter, val_str)

            painter.setPen(QColor(theme.SUBTEXT))
            painter.setFont(QFont("Segoe UI", 8))
            short = label[:5] if len(label) > 5 else label
            painter.drawText(QRect(x - 20, pad_t + chart_h + 8, 40, 18), Qt.AlignCenter, short)

        # Axes
        painter.setPen(QPen(QColor(theme.BORDER), 1))
        painter.drawLine(pad_l - 2, pad_t, pad_l - 2, pad_t + chart_h)
        painter.drawLine(pad_l - 2, pad_t + chart_h, rect.width() - pad_r, pad_t + chart_h)

        painter.end()


# ══════════════════════════════════════════════════════════════════
#  PIE CHART
# ══════════════════════════════════════════════════════════════════
class PieChart(BaseChart):
    def __init__(self, title="", data=None, parent=None):
        super().__init__(title, parent)
        self.data = data or []
        self.setMinimumHeight(280)

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()

        path = QPainterPath()
        path.addRoundedRect(0, 0, rect.width(), rect.height(), 14, 14)
        painter.fillPath(path, QColor(theme.CARD))

        self.draw_title(painter, rect)

        if not self.data:
            self.draw_no_data(painter, rect)
            painter.end()
            return

        total = sum(d.get("revenue", d.get("value", d.get("total", 0))) for d in self.data)
        if total == 0:
            self.draw_no_data(painter, rect)
            painter.end()
            return

        # Pie size
        pie_size = min(rect.width() * 0.45, rect.height() - 80)
        pie_x = 20
        pie_y = int((rect.height() - pie_size) / 2) + 10
        pie_rect = QRect(int(pie_x), int(pie_y), int(pie_size), int(pie_size))

        start_angle = 90 * 16
        for i, d in enumerate(self.data):
            val = d.get("revenue", d.get("value", d.get("total", 0)))
            label = d.get("category", d.get("label", d.get("name", f"Item {i+1}")))
            color = CHART_COLORS[i % len(CHART_COLORS)]
            span = int((val / total) * 360 * 16)

            painter.setBrush(QBrush(QColor(color)))
            painter.setPen(QPen(QColor(theme.CARD), 2))
            painter.drawPie(pie_rect, start_angle, span)
            start_angle += span

        # Legend
        legend_x = int(pie_x + pie_size + 20)
        legend_y = 50
        painter.setFont(QFont("Segoe UI", 9))
        for i, d in enumerate(self.data):
            val = d.get("revenue", d.get("value", d.get("total", 0)))
            label = d.get("category", d.get("label", d.get("name", f"Item {i+1}")))
            color = CHART_COLORS[i % len(CHART_COLORS)]
            pct = (val / total * 100) if total else 0

            painter.setBrush(QBrush(QColor(color)))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(legend_x, legend_y + i * 26, 12, 12, 3, 3)

            painter.setPen(QColor(theme.TEXT))
            painter.setFont(QFont("Segoe UI", 9))
            short = label[:14] if len(label) > 14 else label
            painter.drawText(legend_x + 18, legend_y + i * 26, 160, 14,
                             Qt.AlignLeft | Qt.AlignVCenter,
                             f"{short}  {pct:.1f}%")

        painter.end()


# ══════════════════════════════════════════════════════════════════
#  HORIZONTAL BAR CHART
# ══════════════════════════════════════════════════════════════════
class HBarChart(BaseChart):
    def __init__(self, title="", data=None, parent=None):
        super().__init__(title, parent)
        self.data = data or []
        self.setMinimumHeight(300)

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()

        path = QPainterPath()
        path.addRoundedRect(0, 0, rect.width(), rect.height(), 14, 14)
        painter.fillPath(path, QColor(theme.CARD))

        self.draw_title(painter, rect)

        if not self.data:
            self.draw_no_data(painter, rect)
            painter.end()
            return

        pad_l, pad_r, pad_t, pad_b = 140, 80, 50, 20
        chart_w = rect.width() - pad_l - pad_r
        chart_h = rect.height() - pad_t - pad_b

        items = self.data[:8]
        max_val = max((d.get("total_qty", d.get("value", 0)) for d in items), default=1)
        if max_val == 0:
            max_val = 1

        row_h = chart_h // len(items) if items else 1
        bar_h = max(14, int(row_h * 0.55))

        for i, d in enumerate(items):
            val = d.get("total_qty", d.get("value", 0))
            label = d.get("name", d.get("label", f"Item {i+1}"))
            color = CHART_COLORS[i % len(CHART_COLORS)]
            bar_w = int((val / max_val) * chart_w)
            y = pad_t + i * row_h + (row_h - bar_h) // 2

            # Label
            painter.setPen(QColor(theme.SUBTEXT))
            painter.setFont(QFont("Segoe UI", 9))
            short = label[:16] if len(label) > 16 else label
            painter.drawText(QRect(8, y, pad_l - 12, bar_h),
                             Qt.AlignRight | Qt.AlignVCenter, short)

            # Bar
            grad = QLinearGradient(pad_l, y, pad_l + bar_w, y)
            grad.setColorAt(0, QColor(color))
            grad.setColorAt(1, QColor(color + "88"))
            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.NoPen)
            bp = QPainterPath()
            bp.addRoundedRect(pad_l, y, max(bar_w, 4), bar_h, 4, 4)
            painter.fillPath(bp, QBrush(grad))

            # Value
            painter.setPen(QColor(theme.TEXT))
            painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
            painter.drawText(QRect(pad_l + bar_w + 6, y, 60, bar_h),
                             Qt.AlignLeft | Qt.AlignVCenter, str(int(val)))

        painter.end()


# ══════════════════════════════════════════════════════════════════
#  MINI STAT BAR
# ══════════════════════════════════════════════════════════════════
class MiniProgressBar(QWidget):
    def __init__(self, label, value, max_value, color=None, parent=None):
        super().__init__(parent)
        self.label = label
        self.value = value
        self.max_value = max_value if max_value > 0 else 1
        self.color = color or theme.ACCENT
        self.setFixedHeight(44)
        self.setStyleSheet("background: transparent;")

    def set_value(self, value, max_value=None):
        self.value = value
        if max_value:
            self.max_value = max_value if max_value > 0 else 1
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        w, h = rect.width(), rect.height()

        # Label
        painter.setPen(QColor(theme.TEXT))
        painter.setFont(QFont("Segoe UI", 10))
        painter.drawText(QRect(0, 0, w - 60, 20), Qt.AlignLeft | Qt.AlignVCenter, self.label)

        # Value
        painter.setPen(QColor(self.color))
        painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
        painter.drawText(QRect(w - 60, 0, 60, 20), Qt.AlignRight | Qt.AlignVCenter,
                         str(int(self.value)))

        # Track
        track_y = 26
        track_h = 8
        painter.setBrush(QBrush(QColor(theme.CARD2)))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, track_y, w, track_h, 4, 4)

        # Fill
        fill_w = int((self.value / self.max_value) * w)
        if fill_w > 0:
            grad = QLinearGradient(0, track_y, fill_w, track_y)
            grad.setColorAt(0, QColor(self.color))
            grad.setColorAt(1, QColor(self.color + "aa"))
            painter.setBrush(QBrush(grad))
            painter.drawRoundedRect(0, track_y, fill_w, track_h, 4, 4)

        painter.end()