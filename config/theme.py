# config/theme.py

from PyQt5.QtWidgets import QPushButton, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy
from PyQt5.QtCore import Qt
from widgets.app_icons import app_icon, action_icon, btn_icon_size

FONT_BASE = 16
FONT_SM   = 14
FONT_LG   = 20
FONT_XL   = 26

C_CREAM  = "#FFFFFF"
C_PEACH  = "#FFEBCC"
C_SKY    = "#BFDDF0"
C_BLUE   = "#8CC0EB"

GREEN  = "#22c55e"
RED    = "#ef4444"
YELLOW = "#eab308"

_current_mode = "light"


class _Palette:
    __slots__ = (
        "BG", "SIDEBAR", "CARD", "CARD2", "ACCENT", "ACCENT2",
        "TEXT", "SUBTEXT", "BORDER", "BTN_TEXT", "ALERT_BG", "ALERT_TEXT",
    )

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


LIGHT = _Palette(
    BG="#0F1623",
    SIDEBAR="#151D2E",
    CARD="#1A2332",
    CARD2="#1E2A3A",
    ACCENT="#4F46E5",
    ACCENT2="#06B6D4",
    TEXT="#FFFFFF",
    SUBTEXT="#94A3B8",
    BORDER="#2A3A4E",
    BTN_TEXT="#FFFFFF",
    ALERT_BG="#EF4444",
    ALERT_TEXT="#FFFFFF",
)

DARK = _Palette(
    BG="#0B0F19",
    SIDEBAR="#111827",
    CARD="#1F2937",
    CARD2="#374151",
    ACCENT="#818CF8",
    ACCENT2="#38BDF8",
    TEXT="#F9FAFB",
    SUBTEXT="#9CA3AF",
    BORDER="#374151",
    BTN_TEXT="#FFFFFF",
    ALERT_BG="#EF4444",
    ALERT_TEXT="#FFFFFF",
)

_active = LIGHT


def _sync():
    global BG, SIDEBAR, CARD, CARD2, ACCENT, ACCENT2, TEXT, SUBTEXT, BORDER
    global BTN_TEXT, ALERT_BG, ALERT_TEXT, STYLE
    p = _active
    BG = p.BG
    SIDEBAR = p.SIDEBAR
    CARD = p.CARD
    CARD2 = p.CARD2
    ACCENT = p.ACCENT
    ACCENT2 = p.ACCENT2
    TEXT = p.TEXT
    SUBTEXT = p.SUBTEXT
    BORDER = p.BORDER
    BTN_TEXT = p.BTN_TEXT
    ALERT_BG = p.ALERT_BG
    ALERT_TEXT = p.ALERT_TEXT
    STYLE = build_stylesheet()


def get_mode():
    return _current_mode


def is_dark():
    return _current_mode == "dark"


def set_mode(mode):
    global _active, _current_mode
    _current_mode = mode
    _active = DARK if mode == "dark" else LIGHT
    _sync()


def toggle_mode():
    set_mode("dark" if _current_mode == "light" else "light")
    return _current_mode


def build_stylesheet():
    p = _active
    return f"""
QMainWindow, QWidget {{
    background: {p.BG};
    color: {p.TEXT};
    font-family: 'Segoe UI';
    font-size: {FONT_BASE}px;
}}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{
    background: {p.CARD2};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {p.ACCENT};
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    background: {p.CARD2};
    border: 1.5px solid {p.BORDER};
    border-radius: 10px;
    padding: 10px 14px;
    color: {p.TEXT};
    font-size: {FONT_BASE}px;
    min-height: 20px;
}}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1.5px solid {p.ACCENT};
}}
QComboBox::drop-down {{ border: none; width: 28px; }}
QComboBox::down-arrow {{ image: none; }}
QComboBox QAbstractItemView {{
    background: {p.CARD2};
    border: 1px solid {p.BORDER};
    selection-background-color: {p.ACCENT};
    color: {p.TEXT};
    font-size: {FONT_BASE}px;
}}
QTableWidget {{
    background: {p.CARD};
    border: none;
    border-radius: 12px;
    gridline-color: {p.BORDER};
    color: {p.TEXT};
    font-size: {FONT_BASE}px;
}}
QTableWidget::item {{
    padding: 12px;
    color: {p.TEXT};
}}
QTableWidget::item:selected {{
    background: {p.ACCENT};
    color: {p.BTN_TEXT};
}}
QHeaderView::section {{
    background: {p.CARD2};
    color: {p.SUBTEXT};
    font-size: {FONT_SM}px;
    font-weight: bold;
    letter-spacing: 1px;
    padding: 14px;
    border: none;
    border-bottom: 1px solid {p.BORDER};
    text-transform: uppercase;
}}
QTabWidget::pane {{ border: none; background: transparent; }}
QTabBar::tab {{
    background: transparent;
    color: {p.SUBTEXT};
    padding: 12px 28px;
    font-size: {FONT_BASE}px;
    border-bottom: 3px solid transparent;
    margin-right: 6px;
}}
QTabBar::tab:selected {{
    color: {p.ACCENT};
    border-bottom: 3px solid {p.ACCENT};
    font-weight: bold;
}}
QDialog, QMessageBox {{
    background-color: {p.CARD};
    color: {p.TEXT};
}}
QDialog QLabel, QMessageBox QLabel {{
    color: {p.TEXT};
    background-color: transparent;
}}
QDialog QFrame, QMessageBox QFrame {{
    background-color: {p.CARD};
    color: {p.TEXT};
}}
QMessageBox QAbstractItemView {{
    background-color: {p.CARD};
    color: {p.TEXT};
}}
/* Force all child QWidgets inside dialogs to use card background */
QDialog > QWidget, QMessageBox > QWidget {{
    background-color: {p.CARD};
    color: {p.TEXT};
}}
QMessageBox QPushButton {{
    background-color: {p.ACCENT};
    color: {p.BTN_TEXT};
    border: none;
    border-radius: 8px;
    padding: 8px 24px;
    font-size: {FONT_SM}px;
    font-weight: bold;
    min-width: 75px;
}}
QMessageBox QPushButton:hover {{
    background-color: {p.ACCENT2};
    color: #ffffff;
}}
QMessageBox QPushButton:pressed {{
    background-color: {p.ACCENT};
    color: #ffffff;
}}
QCalendarWidget {{
    background-color: {p.BG};
    border: 1.5px solid {p.BORDER};
    border-radius: 12px;
}}
QCalendarWidget QWidget#qt_calendar_navigationbar {{
    background-color: {p.ACCENT};
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
}}
QCalendarWidget QWidget#qt_calendar_navigationbar QToolButton {{
    color: {p.BTN_TEXT};
    font-size: {FONT_SM}px;
    font-weight: bold;
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 4px;
    min-height: 28px;
}}
QCalendarWidget QWidget#qt_calendar_navigationbar QToolButton:hover {{
    background-color: rgba(255, 255, 255, 0.2);
}}
QCalendarWidget QWidget#qt_calendar_navigationbar QToolButton::menu-indicator {{
    image: none;
}}
QCalendarWidget QWidget {{
    alternate-background-color: {p.CARD2};
}}
QCalendarWidget QAbstractItemView:enabled {{
    color: {p.TEXT};
    background-color: {p.CARD};
    selection-background-color: {p.ACCENT};
    selection-color: {p.BTN_TEXT};
    border: none;
}}
QCalendarWidget QAbstractItemView:disabled {{
    color: {p.SUBTEXT};
}}
QCalendarWidget QHeaderView::section {{
    background-color: {p.CARD2};
    color: {p.SUBTEXT};
    font-size: {FONT_SM}px;
    font-weight: bold;
    border: none;
    padding: 4px;
}}
QDateEdit {{
    background: {p.CARD2};
    border: 1.5px solid {p.BORDER};
    border-radius: 10px;
    padding: 10px 14px;
    color: {p.TEXT};
    font-size: {FONT_BASE}px;
}}
QDateEdit:focus {{
    border: 1.5px solid {p.ACCENT};
}}
QDateEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 28px;
    border: none;
    border-left: 1px solid {p.BORDER};
    border-top-right-radius: 10px;
    border-bottom-right-radius: 10px;
    background: transparent;
}}
QDateEdit::down-arrow {{
    image: none;
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid {p.TEXT};
}}
"""


def apply_to_app(app, mode=None):
    if mode:
        set_mode(mode)
    app.setStyleSheet(build_stylesheet())


_sync()


def make_btn(text, color=None, text_color=None, radius=10, pad="12px 24px", font_size=15):
    color = color or ACCENT
    text_color = text_color or BTN_TEXT
    btn = QPushButton(text)
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background: {color};
            color: {text_color};
            border: none;
            border-radius: {radius}px;
            padding: {pad};
            font-size: {font_size}px;
            font-weight: bold;
        }}
        QPushButton:hover {{ background: {color}dd; }}
        QPushButton:pressed {{ background: {color}aa; }}
    """)
    return btn


def make_icon_btn(text, color=None, text_color=None, icon_name=None,
                  icon_color="#ffffff", radius=10, pad="10px 18px", font_size=14):
    color = color or ACCENT
    text_color = text_color or BTN_TEXT
    btn = QPushButton(text)
    btn.setCursor(Qt.PointingHandCursor)
    if icon_name:
        btn.setIcon(action_icon(icon_name, color, icon_color))
        btn.setIconSize(btn_icon_size())
    btn.setStyleSheet(f"""
        QPushButton {{
            background: {color};
            color: {text_color};
            border: none;
            border-radius: {radius}px;
            padding: {pad};
            font-size: {font_size}px;
            font-weight: bold;
            text-align: left;
        }}
        QPushButton:hover {{ background: {color}dd; }}
        QPushButton:pressed {{ background: {color}aa; }}
    """)
    return btn


class Card(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.refresh_style()

    def refresh_style(self):
        self.setStyleSheet(f"""
            QFrame {{
                background: {CARD};
                border-radius: 16px;
                border: 1px solid {BORDER};
            }}
        """)


class StatCard(Card):
    def __init__(self, icon_key, label, value, color, clicked_callback=None):
        super().__init__()
        self.icon_key = icon_key
        self.label_text = label
        self.val_color = color
        self.clicked_callback = clicked_callback
        if clicked_callback:
            self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumHeight(120)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 22)

        top = QHBoxLayout()
        self.icon_lbl = QLabel()
        self.icon_lbl.setFixedSize(42, 42)
        self.icon_lbl.setStyleSheet("background: transparent; border: none;")
        top.addWidget(self.icon_lbl)
        top.addStretch()
        layout.addLayout(top)

        self.val_lbl = QLabel(str(value))
        self.lbl = QLabel(label)
        layout.addWidget(self.val_lbl)
        layout.addWidget(self.lbl)
        self.refresh_style()

    def refresh_style(self):
        super().refresh_style()
        if not hasattr(self, "lbl"):
            return
        self.icon_lbl.setPixmap(app_icon(self.icon_key, self.val_color).pixmap(42, 42))
        self.val_lbl.setStyleSheet(
            f"font-size: 32px; font-weight: bold; color: {self.val_color}; "
            f"background: transparent; border: none;"
        )
        self.lbl.setStyleSheet(
            f"color: {SUBTEXT}; font-size: {FONT_SM}px; background: transparent; border: none;"
        )

    def update_value(self, v):
        self.val_lbl.setText(str(v))

    def mousePressEvent(self, event):
        if self.clicked_callback:
            self.clicked_callback()
        super().mousePressEvent(event)

