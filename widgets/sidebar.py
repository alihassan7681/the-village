# widgets/sidebar.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QButtonGroup, QFrame, QSizePolicy, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from config.theme import (
    SIDEBAR, CARD2, ACCENT, SUBTEXT, TEXT, BORDER,
    GREEN, FONT_SM, FONT_LG
)
from widgets.app_icons import app_icon, app_icon_white, icon_size
import datetime


class SideBtn(QPushButton):
    """Navbar-style sidebar button with drawn icon."""

    def __init__(self, icon_key, color, text, badge=None, parent=None):
        super().__init__(parent)
        self.icon_key = icon_key
        self.icon_color = color
        self.label_text = text
        self.badge_count = badge
        self._build()

    def _build(self):
        display = self.label_text
        if self.badge_count:
            display += f"  ({self.badge_count})"
        self.setText(f"  {display}")
        self.setIcon(app_icon(self.icon_key, self.icon_color))
        self.setIconSize(icon_size())
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(58)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._apply_style()

    def _apply_style(self):
        import config.theme as T
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {T.SUBTEXT};
                border: 1px solid transparent;
                border-radius: 14px;
                text-align: left;
                padding: 14px 16px 14px 12px;
                font-size: 16px;
                font-family: 'Segoe UI';
                font-weight: 500;
            }}
            QPushButton:hover {{
                background: {T.CARD2};
                color: {T.TEXT};
                border: 1px solid {T.BORDER};
            }}
            QPushButton:checked {{
                background: {T.ACCENT};
                color: white;
                font-weight: bold;
                border: 1px solid {T.ACCENT};
            }}
        """)

    def set_badge(self, count):
        self.badge_count = count
        self._build()

    def clear_badge(self):
        self.badge_count = None
        self._build()


class SidebarSeparator(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFixedHeight(1)
        self.setStyleSheet(f"background: {BORDER}; border: none; margin: 8px 10px;")


class SidebarSectionLabel(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text.upper(), parent)
        self.setStyleSheet(f"""
            color: {SUBTEXT};
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 2px;
            padding: 12px 18px 6px 18px;
            font-family: 'Segoe UI';
        """)


class SidebarClock(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            background: {CARD2};
            border-radius: 14px;
            border: 1px solid {BORDER};
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        self.time_lbl = QLabel()
        self.time_lbl.setStyleSheet(f"""
            color: {ACCENT};
            font-size: 28px;
            font-weight: bold;
            font-family: 'Segoe UI';
            background: transparent;
        """)
        self.time_lbl.setAlignment(Qt.AlignCenter)

        self.date_lbl = QLabel()
        self.date_lbl.setStyleSheet(f"""
            color: {SUBTEXT};
            font-size: 13px;
            font-family: 'Segoe UI';
            background: transparent;
        """)
        self.date_lbl.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.time_lbl)
        layout.addWidget(self.date_lbl)

        from PyQt5.QtCore import QTimer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        self.update_time()

    def update_time(self):
        now = datetime.datetime.now()
        self.time_lbl.setText(now.strftime("%I:%M %p"))
        self.date_lbl.setText(now.strftime("%a, %d %b %Y"))


class SidebarQuickStat(QWidget):
    def __init__(self, icon_key, label, value, color, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            background: {CARD2};
            border-radius: 12px;
            border: 1px solid {BORDER};
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(app_icon(icon_key, color).pixmap(34, 34))
        icon_lbl.setFixedSize(34, 34)
        layout.addWidget(icon_lbl)

        right = QVBoxLayout()
        right.setSpacing(2)

        self.val_lbl = QLabel(str(value))
        self.val_lbl.setStyleSheet(f"""
            font-size: 16px;
            font-weight: bold;
            color: {color};
            background: transparent;
            border: none;
        """)

        lbl = QLabel(label)
        lbl.setStyleSheet(f"""
            font-size: 12px;
            color: {SUBTEXT};
            background: transparent;
            border: none;
        """)

        right.addWidget(self.val_lbl)
        right.addWidget(lbl)
        layout.addLayout(right)
        layout.addStretch()

    def update_value(self, v):
        self.val_lbl.setText(str(v))


class Sidebar(QWidget):
    page_changed = pyqtSignal(int)

    # (label, icon_key, color, section)
    NAV_ITEMS = [
        ("Dashboard",     "dashboard",    "#6366f1", "main"),
        ("Menu",          "menu",         "#f97316", "main"),
        ("Orders",        "orders",       "#22c55e", "main"),
        ("Order History", "billing",      "#eab308", "main"),
        ("Inventory",     "inventory",    "#8b5cf6", "main"),
        ("Daily Report",  "daily_report", "#06b6d4", "reports"),
        ("Records",       "records",      "#a855f7", "reports"),
        ("Analytics",     "analytics",    "#6366f1", "reports"),
        ("Customers",     "customers",    "#f97316", "reports"),
        ("Reservations",  "reservations", "#22c55e", "reports"),
        ("Staff",         "staff",        "#64748b", "admin"),
        ("Expenses",      "expenses",     "#ef4444", "admin"),
    ]

    PAGE_TITLES = [item[0] for item in NAV_ITEMS]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(260)
        self.setMaximumWidth(320)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.setStyleSheet(f"""
            QWidget {{
                background: {SIDEBAR};
                border-right: 1px solid {BORDER};
            }}
        """)
        self._build()

    def _build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background: transparent; border: none;")

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(14, 0, 14, 16)
        layout.setSpacing(4)

        logo_widget = QWidget()
        logo_widget.setStyleSheet("background: transparent;")
        logo_lay = QVBoxLayout(logo_widget)
        logo_lay.setContentsMargins(8, 16, 8, 8)
        logo_lay.setSpacing(4)

        logo = QLabel("The Village")
        logo.setStyleSheet(f"""
            font-size: {FONT_LG}px;
            font-weight: bold;
            color: {ACCENT};
            background: transparent;
            font-family: 'Segoe UI';
        """)
        sub = QLabel("Restaurant Management")
        sub.setStyleSheet(f"""
            font-size: {FONT_SM}px;
            color: {SUBTEXT};
            background: transparent;
            font-family: 'Segoe UI';
        """)
        logo_lay.addWidget(logo)
        logo_lay.addWidget(sub)
        layout.addWidget(logo_widget)

        self.clock = SidebarClock()
        layout.addWidget(self.clock)
        layout.addWidget(SidebarSeparator())

        layout.addWidget(SidebarSectionLabel("Navigation"))

        self.btn_group = QButtonGroup()
        self.btn_group.setExclusive(True)
        self.nav_btns = []

        current_section = None
        idx = 0

        for label, icon_key, color, section in self.NAV_ITEMS:
            if section != current_section:
                current_section = section
                section_names = {
                    "main":    "Main Menu",
                    "reports": "Reports",
                    "admin":   "Administration",
                }
                layout.addWidget(SidebarSectionLabel(section_names[section]))

            btn = SideBtn(icon_key, color, label)
            btn.clicked.connect(lambda checked, i=idx: self.page_changed.emit(i))
            self.btn_group.addButton(btn)
            self.nav_btns.append(btn)
            layout.addWidget(btn)
            idx += 1

        layout.addWidget(SidebarSeparator())
        layout.addWidget(SidebarSectionLabel("Live Stats"))

        from database.db import DB
        self.stat_revenue = SidebarQuickStat(
            "billing", "Today Revenue",
            f"Rs {DB.today_revenue():,.0f}", GREEN
        )
        self.stat_orders = SidebarQuickStat(
            "orders", "Active Orders",
            len(DB.get_active_orders()), ACCENT
        )
        layout.addWidget(self.stat_revenue)
        layout.addSpacing(6)
        layout.addWidget(self.stat_orders)
        layout.addStretch()

        scroll.setWidget(container)
        outer.addWidget(scroll, 1)

        footer = QWidget()
        footer.setStyleSheet("background: transparent;")
        footer.setFixedHeight(44)
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(14, 8, 14, 8)

        db_dot = QLabel("●")
        db_dot.setStyleSheet(f"color: {GREEN}; font-size: 12px; background: transparent;")
        db_lbl = QLabel("Database Connected")
        db_lbl.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px; background: transparent;")
        fl.addWidget(db_dot)
        fl.addWidget(db_lbl)
        fl.addStretch()

        version = QLabel("v3.2")
        version.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px; background: transparent;")
        fl.addWidget(version)
        outer.addWidget(footer)

        self.nav_btns[0].setChecked(True)
        self.logo = logo
        self.sub = sub

    def apply_theme(self):
        import config.theme as T
        self.setStyleSheet(f"""
            QWidget {{
                background: {T.SIDEBAR};
                border-right: 1px solid {T.BORDER};
            }}
        """)
        self.logo.setStyleSheet(f"""
            font-size: {FONT_LG}px;
            font-weight: bold;
            color: {T.ACCENT};
            background: transparent;
            font-family: 'Segoe UI';
        """)
        self.sub.setStyleSheet(f"""
            font-size: {FONT_SM}px;
            color: {T.SUBTEXT};
            background: transparent;
            font-family: 'Segoe UI';
        """)
        for btn in self.nav_btns:
            btn._apply_style()

    def set_active(self, idx):
        if 0 <= idx < len(self.nav_btns):
            self.nav_btns[idx].setChecked(True)

    def set_badge(self, idx, count):
        if 0 <= idx < len(self.nav_btns):
            self.nav_btns[idx].set_badge(count)

    def clear_badge(self, idx):
        if 0 <= idx < len(self.nav_btns):
            self.nav_btns[idx].clear_badge()

    def refresh_stats(self):
        from database.db import DB
        self.stat_revenue.update_value(f"Rs {DB.today_revenue():,.0f}")
        self.stat_orders.update_value(len(DB.get_active_orders()))
