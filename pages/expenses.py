# pages/expenses.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QLineEdit, QComboBox, QDoubleSpinBox,
    QTextEdit, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, make_btn
from database.db import DB
from widgets.charts import PieChart, BarChart


class ExpensesPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(16)

        h = QHBoxLayout()
        lbl = QLabel("💸  Expense Tracker")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        add_btn = make_btn("+ Add Expense", ACCENT)
        add_btn.clicked.connect(self.add_expense_dialog)
        ref = make_btn("🔄 Refresh", CARD2, TEXT)
        ref.clicked.connect(self.refresh)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(ref)
        h.addWidget(add_btn)
        root.addLayout(h)

        # ── Summary Cards ─────────────────────────────
        cards_row = QHBoxLayout()
        cards_row.setSpacing(12)
        self.card_today_exp   = self._card("💸 Today Expenses",    f"Rs {DB.today_expenses():,.0f}",    RED)
        self.card_monthly_exp = self._card("📅 Monthly Expenses",  f"Rs {DB.monthly_expenses():,.0f}",  YELLOW)
        self.card_today_rev   = self._card("💰 Today Revenue",     f"Rs {DB.today_revenue():,.0f}",     GREEN)
        self.card_profit      = self._card("📈 Net Profit (Today)",f"Rs {DB.net_profit_today():,.0f}",  ACCENT2)
        for c in [self.card_today_exp, self.card_monthly_exp, self.card_today_rev, self.card_profit]:
            cards_row.addWidget(c)
        root.addLayout(cards_row)

        # ── Charts ────────────────────────────────────
        charts_row = QHBoxLayout()
        charts_row.setSpacing(16)
        self.pie_expenses = PieChart("💸 Expenses by Category")
        self.pie_expenses.setMinimumHeight(260)
        charts_row.addWidget(self.pie_expenses, 2)

        self.bar_profit = BarChart("📈 Revenue vs Expenses (7 days)", [], GREEN)
        self.bar_profit.setMinimumHeight(260)
        charts_row.addWidget(self.bar_profit, 3)
        root.addLayout(charts_row)

        # ── Filter ────────────────────────────────────
        frow = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Search expenses...")
        self.search.setFixedHeight(38)
        self.search.textChanged.connect(self.refresh)

        self.cat_filter = QComboBox()
        self.cat_filter.setFixedHeight(38)
        self.cat_filter.setFixedWidth(170)
        self.cat_filter.addItems(["All Categories", "Ingredients", "Utilities",
                                   "Staff", "Maintenance", "Marketing", "Other"])
        self.cat_filter.currentTextChanged.connect(self.refresh)

        self.date_filter = QComboBox()
        self.date_filter.setFixedHeight(38)
        self.date_filter.setFixedWidth(150)
        self.date_filter.addItems(["All Dates", "Today", "This Month"])
        self.date_filter.currentTextChanged.connect(self.refresh)

        frow.addWidget(self.search, 3)
        frow.addWidget(self.cat_filter)
        frow.addWidget(self.date_filter)
        root.addLayout(frow)

        # ── Table ─────────────────────────────────────
        self.tbl = QTableWidget()
        self.tbl.setColumnCount(6)
        self.tbl.setHorizontalHeaderLabels(["#", "Title", "Category", "Amount", "Date", "Action"])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl.verticalHeader().setVisible(False)
        root.addWidget(self.tbl)

        self.refresh()

    def _card(self, label, value, color):
        card = Card()
        card.setFixedHeight(72)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 10, 16, 10)
        lay.setSpacing(2)
        l = QLabel(label)
        l.setStyleSheet(f"color: {SUBTEXT}; font-size: 11px; background: transparent; border: none;")
        v = QLabel(value)
        v.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; background: transparent; border: none;")
        lay.addWidget(l)
        lay.addWidget(v)
        card._v = v
        return card

    def refresh(self):
        self.card_today_exp._v.setText(f"Rs {DB.today_expenses():,.0f}")
        self.card_monthly_exp._v.setText(f"Rs {DB.monthly_expenses():,.0f}")
        self.card_today_rev._v.setText(f"Rs {DB.today_revenue():,.0f}")
        profit = DB.net_profit_today()
        self.card_profit._v.setText(f"Rs {profit:,.0f}")
        self.card_profit._v.setStyleSheet(
            f"color: {GREEN if profit >= 0 else RED}; font-size: 18px; "
            f"font-weight: bold; background: transparent; border: none;"
        )

        cat_data = DB.expenses_by_category()
        self.pie_expenses.set_data(cat_data)
        self.bar_profit.set_data(DB.revenue_by_date(7), GREEN)

        expenses = DB.get_expenses(200)
        search   = self.search.text().lower()
        cat_f    = self.cat_filter.currentText()
        date_f   = self.date_filter.currentText()

        if search:
            expenses = [e for e in expenses if search in e["title"].lower()]
        if cat_f != "All Categories":
            expenses = [e for e in expenses if e["category"] == cat_f]

        today = datetime.datetime.now().strftime("%d-%m-%Y")
        month = datetime.datetime.now().strftime("%m-%Y")
        if date_f == "Today":
            expenses = [e for e in expenses if e["date"] == today]
        elif date_f == "This Month":
            expenses = [e for e in expenses if e.get("date", "").endswith(month)]

        self.tbl.setRowCount(len(expenses))
        for r, e in enumerate(expenses):
            self.tbl.setItem(r, 0, QTableWidgetItem(str(e["id"])))
            self.tbl.setItem(r, 1, QTableWidgetItem(e["title"]))
            self.tbl.setItem(r, 2, QTableWidgetItem(e["category"]))
            amt = QTableWidgetItem(f"Rs {e['amount']:,.0f}")
            amt.setForeground(QColor(RED))
            self.tbl.setItem(r, 3, amt)
            self.tbl.setItem(r, 4, QTableWidgetItem(e.get("date", "")))

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            eid = e["id"]
            del_btn = make_btn("🗑️ Delete", RED, pad="4px 12px", font_size=11)
            del_btn.clicked.connect(lambda _, i=eid: self.delete_expense(i))
            cl.addWidget(del_btn)
            self.tbl.setCellWidget(r, 5, cell)
            self.tbl.setRowHeight(r, 44)

    def add_expense_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Add Expense")
        dlg.setFixedSize(400, 320)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        title_lbl = QLabel("💸 Add New Expense")
        title_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {ACCENT};")
        lay.addWidget(title_lbl)

        title = QLineEdit()
        title.setPlaceholderText("Expense Title")
        title.setFixedHeight(36)

        amount = QDoubleSpinBox()
        amount.setRange(0, 9999999)
        amount.setPrefix("Rs ")
        amount.setFixedHeight(36)

        category = QComboBox()
        category.setFixedHeight(36)
        category.addItems(["Ingredients", "Utilities", "Staff",
                           "Maintenance", "Marketing", "General", "Other"])

        note = QLineEdit()
        note.setPlaceholderText("Note (optional)")
        note.setFixedHeight(36)

        for lbl_text, widget in [("Title", title), ("Amount", amount),
                                   ("Category", category), ("Note", note)]:
            row = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFixedWidth(80)
            l.setStyleSheet(f"color: {SUBTEXT};")
            row.addWidget(l)
            row.addWidget(widget)
            lay.addLayout(row)

        btn_row = QHBoxLayout()
        save   = make_btn("💾 Save", GREEN)
        cancel = make_btn("Cancel", CARD2, TEXT)
        save.clicked.connect(dlg.accept)
        cancel.clicked.connect(dlg.reject)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        lay.addLayout(btn_row)

        if dlg.exec_() and title.text().strip():
            DB.add_expense(title.text().strip(), amount.value(),
                           category.currentText(), note.text().strip())
            self.refresh()

    def delete_expense(self, eid):
        reply = QMessageBox.question(
            self, "Delete", "Delete this expense?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            DB.delete_expense(eid)
            self.refresh()