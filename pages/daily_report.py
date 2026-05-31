# pages/daily_report.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit, QSizePolicy
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QColor
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW, TEXT, SUBTEXT, CARD2
)
from config.theme import StatCard, make_btn, FONT_XL
from database.db import DB
from utils.print_report import build_daily_report_text, print_text


class DailyReportPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(36, 30, 36, 30)
        root.setSpacing(20)

        header = QHBoxLayout()
        title = QLabel("Daily Sales & Profit / Loss")
        title.setStyleSheet(f"font-size: {FONT_XL}px; font-weight: bold; color: {TEXT};")
        print_btn = make_btn("Print Report", ACCENT2, TEXT, font_size=15)
        print_btn.clicked.connect(self.print_report)
        ref = make_btn("Refresh", CARD2, TEXT, font_size=15)
        ref.clicked.connect(self.refresh)
        header.addWidget(title)
        header.addStretch()
        header.addWidget(print_btn)
        header.addWidget(ref)
        root.addLayout(header)

        date_row = QHBoxLayout()
        select_lbl = QLabel("Select Date:")
        select_lbl.setStyleSheet(f"color: {TEXT}; font-size: 15px; font-weight: bold;")
        date_row.addWidget(select_lbl)
        self.date_pick = QDateEdit()
        self.date_pick.setCalendarPopup(True)
        self.date_pick.setDate(QDate.currentDate())
        self.date_pick.setFixedHeight(44)
        self.date_pick.setFixedWidth(200)
        self.date_pick.dateChanged.connect(self.refresh)
        date_row.addWidget(self.date_pick)
        date_row.addStretch()
        root.addLayout(date_row)

        cards = QHBoxLayout()
        cards.setSpacing(16)
        self.card_sales = StatCard("billing",    "Total Sales", "Rs 0", GREEN)
        self.card_expenses = StatCard("expenses", "Total Expenses", "Rs 0", RED)
        self.card_profit = StatCard("analytics",  "Net Profit / Loss", "Rs 0", ACCENT2)
        self.card_orders = StatCard("orders",     "Total Orders", "0", ACCENT)
        for c in [self.card_sales, self.card_expenses, self.card_profit, self.card_orders]:
            cards.addWidget(c)
        root.addLayout(cards)

        lbl = QLabel("Daily Order Records")
        lbl.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {TEXT};")
        root.addWidget(lbl)

        self.tbl = QTableWidget()
        self.tbl.setColumnCount(6)
        self.tbl.setHorizontalHeaderLabels([
            "Order #", "Customer", "Waiter", "Items", "Total", "Status"
        ])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        root.addWidget(self.tbl, 1)

        self.refresh()

    def print_report(self):
        date_str = self._selected_date()
        summary = DB.get_daily_summary(date_str)
        orders = DB.get_orders_by_date(date_str)
        text = build_daily_report_text(date_str, summary, orders)
        print_text(self, text, show_dialog=True)

    def _selected_date(self):
        return self.date_pick.date().toString("dd-MM-yyyy")

    def refresh(self):
        date_str = self._selected_date()
        summary = DB.get_daily_summary(date_str)

        self.card_sales.update_value(f"Rs {summary['revenue']:,.0f}")
        self.card_expenses.update_value(f"Rs {summary['expenses']:,.0f}")

        profit = summary["profit"]
        profit_color = GREEN if profit >= 0 else RED
        self.card_profit.val_lbl.setStyleSheet(
            f"font-size: 32px; font-weight: bold; color: {profit_color}; "
            f"background: transparent; border: none;"
        )
        self.card_profit.update_value(f"Rs {profit:,.0f}")
        self.card_orders.update_value(str(summary["orders"]))

        orders = DB.get_orders_by_date(date_str)
        self.tbl.setRowCount(len(orders))
        for r, o in enumerate(orders):
            self.tbl.setItem(r, 0, QTableWidgetItem(str(o["id"])))
            self.tbl.setItem(r, 1, QTableWidgetItem(o.get("customer_name") or "Walk-in"))
            self.tbl.setItem(r, 2, QTableWidgetItem(o.get("waiter") or "—"))
            self.tbl.setItem(r, 3, QTableWidgetItem(str(len(o["items"]))))
            self.tbl.setItem(r, 4, QTableWidgetItem(f"Rs {o['total']:,.0f}"))
            si = QTableWidgetItem(o["status"])
            si.setForeground(QColor(
                GREEN if o["status"] == "Completed" else
                RED if o["status"] == "Cancelled" else YELLOW
            ))
            self.tbl.setItem(r, 5, si)
            self.tbl.setRowHeight(r, 52)
