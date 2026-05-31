# pages/analytics.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox, QFrame, QGridLayout, QScrollArea
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, StatCard, make_btn
from database.db import DB
from widgets.charts import BarChart, LineChart, PieChart, HBarChart


class AnalyticsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(16)

        # ── Header ────────────────────────────────────
        h = QHBoxLayout()
        lbl = QLabel("Analytics & Reports")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")

        self.period_cb = QComboBox()
        self.period_cb.setFixedHeight(36)
        self.period_cb.setFixedWidth(160)
        self.period_cb.addItems(["Last 7 Days", "Last 14 Days", "Last 30 Days"])
        self.period_cb.currentIndexChanged.connect(self.refresh)

        ref = make_btn("Refresh", CARD2, TEXT)
        ref.clicked.connect(self.refresh)

        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(self.period_cb)
        h.addWidget(ref)
        root.addLayout(h)

        # ── Summary Stats ─────────────────────────────
        stats = QGridLayout()
        stats.setSpacing(12)
        self.sc_today    = StatCard("billing",     "Today Revenue",   f"Rs {DB.today_revenue():,.0f}",   GREEN)
        self.sc_monthly  = StatCard("daily_report","Monthly Revenue", f"Rs {DB.monthly_revenue():,.0f}", ACCENT2)
        self.sc_profit   = StatCard("analytics",   "Net Profit",      f"Rs {DB.net_profit_today():,.0f}", GREEN)
        self.sc_orders   = StatCard("orders",      "Today Orders",    DB.today_orders_count(),            ACCENT)
        stats.addWidget(self.sc_today,   0, 0)
        stats.addWidget(self.sc_monthly, 0, 1)
        stats.addWidget(self.sc_profit,  0, 2)
        stats.addWidget(self.sc_orders,  0, 3)
        root.addLayout(stats)

        # ── Charts Row 1 ──────────────────────────────
        row1 = QHBoxLayout()
        row1.setSpacing(16)
        self.bar_revenue = BarChart("Daily Revenue", [], GREEN)
        self.bar_revenue.setMinimumHeight(250)
        row1.addWidget(self.bar_revenue, 3)

        self.line_trend = LineChart("Revenue Trend", [], ACCENT2)
        self.line_trend.setMinimumHeight(250)
        row1.addWidget(self.line_trend, 3)
        root.addLayout(row1)

        # ── Charts Row 2 ──────────────────────────────
        row2 = QHBoxLayout()
        row2.setSpacing(16)

        self.pie_category = PieChart("Revenue by Category")
        self.pie_category.setMinimumHeight(280)
        row2.addWidget(self.pie_category, 2)

        self.hbar_items = HBarChart("Top Selling Items")
        self.hbar_items.setMinimumHeight(280)
        row2.addWidget(self.hbar_items, 3)
        root.addLayout(row2)

        # ── Top Items Table ───────────────────────────
        tbl_lbl = QLabel("Top Items Detail")
        tbl_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {TEXT};")
        root.addWidget(tbl_lbl)

        self.top_tbl = QTableWidget()
        self.top_tbl.setColumnCount(4)
        self.top_tbl.setHorizontalHeaderLabels(["Item", "Total Sold", "Revenue", "Rank"])
        self.top_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.top_tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.top_tbl.verticalHeader().setVisible(False)
        self.top_tbl.setFixedHeight(220)
        root.addWidget(self.top_tbl)

        self.refresh()

    def _get_days(self):
        text = self.period_cb.currentText()
        if "14" in text:
            return 14
        elif "30" in text:
            return 30
        return 7

    def refresh(self):
        days = self._get_days()

        self.sc_today.update_value(f"Rs {DB.today_revenue():,.0f}")
        self.sc_monthly.update_value(f"Rs {DB.monthly_revenue():,.0f}")
        self.sc_profit.update_value(f"Rs {DB.net_profit_today():,.0f}")
        self.sc_orders.update_value(DB.today_orders_count())

        rev_data = DB.revenue_by_date(days)
        self.bar_revenue.title = f"Last {days} Days Revenue"
        self.bar_revenue.set_data(rev_data, GREEN)
        self.line_trend.set_data(rev_data, ACCENT2)

        cat_data = DB.revenue_by_category()
        self.pie_category.set_data(cat_data)

        top_items = DB.get_top_selling_items(10)
        self.hbar_items.set_data(top_items)

        self.top_tbl.setRowCount(len(top_items))
        medals = ["1", "2", "3"]
        for r, item in enumerate(top_items):
            rank = medals[r] if r < 3 else str(r + 1)
            self.top_tbl.setItem(r, 0, QTableWidgetItem(item["name"]))
            qty_item = QTableWidgetItem(str(item["total_qty"]))
            qty_item.setForeground(QColor(ACCENT))
            self.top_tbl.setItem(r, 1, qty_item)
            rev_item = QTableWidgetItem(f"Rs {item['total_revenue']:,.0f}")
            rev_item.setForeground(QColor(GREEN))
            self.top_tbl.setItem(r, 2, rev_item)
            self.top_tbl.setItem(r, 3, QTableWidgetItem(rank))
            self.top_tbl.setRowHeight(r, 40)