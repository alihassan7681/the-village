# pages/dashboard.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QGridLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QScrollArea, QFrame
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QFont
import config.theme as theme
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import StatCard, Card, make_btn
from database.db import DB
from widgets.charts import BarChart, LineChart


class DashboardPage(QWidget):
    def __init__(self, main_win=None, parent=None):
        super().__init__(parent)
        self.main_win = main_win
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()
        self._start_timer()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(20)

        # ── Header ────────────────────────────────────
        header = QHBoxLayout()
        left = QVBoxLayout()
        self.title_lbl = QLabel("Dashboard")
        self.subtitle = QLabel(datetime.datetime.now().strftime("%A, %d %B %Y"))
        left.addWidget(self.title_lbl)
        left.addWidget(self.subtitle)
        header.addLayout(left)
        header.addStretch()

        self.refresh_btn = make_btn("Refresh", CARD2, TEXT)
        self.refresh_btn.clicked.connect(self.refresh)
        header.addWidget(self.refresh_btn)
        root.addLayout(header)

        # ── Stat Cards ────────────────────────────────
        cards_lay = QHBoxLayout()
        cards_lay.setSpacing(16)

        def go_to_page(idx):
            if self.main_win:
                self.main_win.sidebar.set_active(idx)
                self.main_win.on_sidebar_change(idx)

        self.sc_revenue  = StatCard("billing",    "Today's Revenue",   f"Rs {DB.today_revenue():,.0f}", GREEN, lambda: go_to_page(3))
        self.sc_monthly  = StatCard("daily_report","Monthly Revenue",  f"Rs {DB.monthly_revenue():,.0f}", ACCENT2, lambda: go_to_page(6))
        self.sc_orders   = StatCard("orders",     "Active Orders",     len(DB.get_active_orders()), ACCENT, lambda: go_to_page(2))
        self.sc_items    = StatCard("menu",       "Menu Items",        len(DB.get_menu()), ACCENT2, lambda: go_to_page(1))
        self.sc_profit   = StatCard("analytics",  "Net Profit Today",  f"Rs {DB.net_profit_today():,.0f}", GREEN, lambda: go_to_page(7))

        for c in [self.sc_revenue, self.sc_monthly, self.sc_orders, self.sc_items, self.sc_profit]:
            cards_lay.addWidget(c)
        root.addLayout(cards_lay)

        # ── Charts Row ────────────────────────────────
        charts_row = QHBoxLayout()
        charts_row.setSpacing(16)

        self.bar_chart = BarChart("Last 7 Days Revenue", DB.revenue_by_date(7), GREEN)
        self.bar_chart.setMinimumHeight(240)
        charts_row.addWidget(self.bar_chart, 3)

        self.line_chart = LineChart("Revenue Trend", DB.revenue_by_date(7), ACCENT2)
        self.line_chart.setMinimumHeight(240)
        charts_row.addWidget(self.line_chart, 3)

        root.addLayout(charts_row)

        # ── Bottom Row ────────────────────────────────
        bottom = QHBoxLayout()
        bottom.setSpacing(16)

        # Recent Orders table
        self.left_card = Card()
        left_layout = QVBoxLayout(self.left_card)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(10)
        self.recent_orders_lbl = QLabel("Recent Orders")
        left_layout.addWidget(self.recent_orders_lbl)

        self.orders_tbl = QTableWidget()
        self.orders_tbl.setColumnCount(5)
        self.orders_tbl.setHorizontalHeaderLabels(["#", "Customer", "Total", "Time", "Status"])
        self.orders_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.orders_tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.orders_tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.orders_tbl.verticalHeader().setVisible(False)
        self.orders_tbl.setFixedHeight(220)
        self.orders_tbl.setStyleSheet("background: transparent; border: none;")
        left_layout.addWidget(self.orders_tbl)
        bottom.addWidget(self.left_card, 3)

        # Quick info panel
        self.right_card = Card()
        right_layout = QVBoxLayout(self.right_card)
        right_layout.setContentsMargins(16, 16, 16, 16)
        right_layout.setSpacing(12)
        self.quick_info_lbl = QLabel("Quick Info")
        right_layout.addWidget(self.quick_info_lbl)

        self.info_labels = {}
        self.info_row_labels = []
        info_items = [
            ("today_orders",   "Today's Orders",   "0"),
            ("total_revenue",  "Total Revenue",     "Rs 0"),
            ("customers",      "Total Customers",   "0"),
            ("staff",          "Active Staff",      "0"),
            ("low_stock",      "Low Stock Items",   "0"),
            ("reservations",   "Upcoming Bookings", "0"),
        ]
        for key, label, default in info_items:
            row = QHBoxLayout()
            l = QLabel(label)
            v = QLabel(default)
            v.setAlignment(Qt.AlignRight)
            row.addWidget(l)
            row.addStretch()
            row.addWidget(v)
            right_layout.addLayout(row)
            self.info_labels[key] = v

            sep = QFrame()
            sep.setFrameShape(QFrame.HLine)
            sep.setFixedHeight(1)
            right_layout.addWidget(sep)
            
            self.info_row_labels.append((l, v, sep))

        right_layout.addStretch()
        bottom.addWidget(self.right_card, 2)
        root.addLayout(bottom)
        
        # Apply initial theme values
        self.apply_theme()

    def apply_theme(self):
        self.title_lbl.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {theme.ACCENT};")
        self.subtitle.setStyleSheet(f"font-size: 13px; color: {theme.SUBTEXT};")
        self.refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background: {theme.CARD2};
                color: {theme.TEXT};
                border: 1.5px solid {theme.BORDER};
                border-radius: 10px;
                padding: 10px 20px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: {theme.CARD2}dd; }}
        """)
        self.recent_orders_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {theme.TEXT}; background: transparent; border: none;")
        self.quick_info_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {theme.TEXT}; background: transparent; border: none;")
        
        self.left_card.refresh_style()
        self.right_card.refresh_style()
        
        self.bar_chart.apply_theme()
        self.line_chart.apply_theme()
        
        self.sc_revenue.refresh_style()
        self.sc_monthly.refresh_style()
        self.sc_orders.refresh_style()
        self.sc_items.refresh_style()
        self.sc_profit.refresh_style()
        
        for l, v, sep in self.info_row_labels:
            l.setStyleSheet(f"color: {theme.SUBTEXT}; font-size: 12px; background: transparent; border: none;")
            v.setStyleSheet(f"color: {theme.TEXT}; font-size: 12px; font-weight: bold; background: transparent; border: none;")
            sep.setStyleSheet(f"background: {theme.BORDER}; border: none;")
            
        self.update()

    def _occupied_tables(self):
        return sum(1 for t in DB.get_tables() if t["status"] == "Occupied")

    def _start_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(30000)

    def refresh(self):
        self.subtitle.setText(datetime.datetime.now().strftime("%A, %d %B %Y"))

        self.sc_revenue.update_value(f"Rs {DB.today_revenue():,.0f}")
        self.sc_monthly.update_value(f"Rs {DB.monthly_revenue():,.0f}")
        self.sc_orders.update_value(len(DB.get_active_orders()))
        self.sc_items.update_value(len(DB.get_menu()))
        self.sc_profit.update_value(f"Rs {DB.net_profit_today():,.0f}")

        self.bar_chart.set_data(DB.revenue_by_date(7), theme.GREEN)
        self.line_chart.set_data(DB.revenue_by_date(7), theme.ACCENT2)

        orders = DB.get_orders(8)
        self.orders_tbl.setRowCount(len(orders))
        tc = QColor(theme.TEXT)
        for r, o in enumerate(orders):
            item_id = QTableWidgetItem(str(o["id"]))
            item_id.setForeground(tc)
            self.orders_tbl.setItem(r, 0, item_id)

            item_cust = QTableWidgetItem(o.get("customer_name") or "—")
            item_cust.setForeground(tc)
            self.orders_tbl.setItem(r, 1, item_cust)

            item_tot = QTableWidgetItem(f"Rs {o['total']:,.0f}")
            item_tot.setForeground(tc)
            self.orders_tbl.setItem(r, 2, item_tot)

            item_time = QTableWidgetItem(o["time"])
            item_time.setForeground(tc)
            self.orders_tbl.setItem(r, 3, item_time)

            si = QTableWidgetItem(o["status"])
            si.setForeground(QColor(
                theme.GREEN if o["status"] == "Completed" else
                theme.RED   if o["status"] == "Cancelled"  else theme.ACCENT
            ))
            self.orders_tbl.setItem(r, 4, si)
            self.orders_tbl.setRowHeight(r, 38)

        menu = DB.get_menu()
        low_stock = sum(1 for m in menu if m["stock"] < 10)
        upcoming  = len(DB.get_upcoming_reservations())

        self.info_labels["today_orders"].setText(str(DB.today_orders_count()))
        self.info_labels["total_revenue"].setText(f"Rs {DB.total_revenue():,.0f}")
        self.info_labels["customers"].setText(str(len(DB.get_customers())))
        self.info_labels["staff"].setText(str(len(DB.get_active_staff())))
        self.info_labels["low_stock"].setText(str(low_stock))
        self.info_labels["reservations"].setText(str(upcoming))