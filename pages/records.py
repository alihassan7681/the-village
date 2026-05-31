# pages/records.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QSizePolicy
)
from PyQt5.QtGui import QColor
from config.theme import (
    GREEN, RED, TEXT, SUBTEXT, CARD2, ACCENT2
)
from config.theme import make_btn, FONT_XL
from database.db import DB
from utils.print_report import build_records_text, print_text


class RecordsPage(QWidget):
    TAB_TITLES = [
        ("Daily Records — Last 30 Days", "date"),
        ("Weekly Records — Last 8 Weeks", "label"),
        ("Monthly Records — Last 12 Months", "label"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(36, 30, 36, 30)
        root.setSpacing(20)

        header = QHBoxLayout()
        title = QLabel("Sales Records")
        title.setStyleSheet(f"font-size: {FONT_XL}px; font-weight: bold; color: {TEXT};")
        self.print_btn = make_btn("Print Report", ACCENT2, TEXT, font_size=15)
        self.print_btn.clicked.connect(self.print_current_tab)
        ref = make_btn("Refresh", CARD2, TEXT, font_size=15)
        ref.clicked.connect(self.refresh)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.print_btn)
        header.addWidget(ref)
        root.addLayout(header)

        hint = QLabel(
            "View sales, expenses, and profit/loss by day, week, or month. "
            "Use Print Report to print the current tab."
        )
        hint.setStyleSheet(f"color: {SUBTEXT}; font-size: 14px;")
        hint.setWordWrap(True)
        root.addWidget(hint)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._make_table(), "Daily (30 Days)")
        self.tabs.addTab(self._make_table(), "Weekly (8 Weeks)")
        self.tabs.addTab(self._make_table(), "Monthly (12 Months)")
        self.tabs.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        root.addWidget(self.tabs, 1)

        self.refresh()

    def _make_table(self):
        tbl = QTableWidget()
        tbl.setColumnCount(6)
        tbl.setHorizontalHeaderLabels([
            "Period", "Sales", "Expenses", "Profit / Loss", "Orders", "Completed"
        ])
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        tbl.verticalHeader().setVisible(False)
        tbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        return tbl

    def _fill_table(self, tbl, records, label_key="date"):
        tbl.setRowCount(len(records))
        for r, rec in enumerate(records):
            label = rec.get(label_key) or rec.get("label", "")
            tbl.setItem(r, 0, QTableWidgetItem(str(label)))
            tbl.setItem(r, 1, QTableWidgetItem(f"Rs {rec['revenue']:,.0f}"))
            tbl.setItem(r, 2, QTableWidgetItem(f"Rs {rec['expenses']:,.0f}"))

            profit = rec["profit"]
            pi = QTableWidgetItem(f"Rs {profit:,.0f}")
            pi.setForeground(QColor(GREEN if profit >= 0 else RED))
            tbl.setItem(r, 3, pi)

            tbl.setItem(r, 4, QTableWidgetItem(str(rec["orders"])))
            tbl.setItem(r, 5, QTableWidgetItem(str(rec["completed_orders"])))
            tbl.setRowHeight(r, 52)

    def _current_records(self):
        idx = self.tabs.currentIndex()
        if idx == 0:
            return DB.get_daily_records(30), "date", self.TAB_TITLES[0]
        if idx == 1:
            return DB.get_weekly_records(8), "label", self.TAB_TITLES[1]
        return DB.get_monthly_records(12), "label", self.TAB_TITLES[2]

    def print_current_tab(self):
        records, label_key, title = self._current_records()
        text = build_records_text(title, records, label_key)
        print_text(self, text, show_dialog=True)

    def refresh(self):
        self._fill_table(self.tabs.widget(0), DB.get_daily_records(30), label_key="date")
        self._fill_table(self.tabs.widget(1), DB.get_weekly_records(8), label_key="label")
        self._fill_table(self.tabs.widget(2), DB.get_monthly_records(12), label_key="label")
