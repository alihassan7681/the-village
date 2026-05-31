# pages/billing.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QLineEdit, QComboBox, QMessageBox,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2
)
from config.theme import Card, make_btn
from pages.order_edit import EditOrderDialog
from database.db import DB
from utils.receipt import show_receipt_dialog


class BillingPage(QWidget):
    def __init__(self, main_win=None, parent=None):
        super().__init__(parent)
        self.main_win = main_win
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(16)

        h = QHBoxLayout()
        lbl = QLabel("Billing & Receipts")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        ref = make_btn("Refresh", CARD2, TEXT, font_size=15)
        ref.clicked.connect(self.refresh)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(ref)
        root.addLayout(h)

        rev_row = QHBoxLayout()
        rev_row.setSpacing(12)
        self.card_today   = self._rev_card("Today",   f"Rs {DB.today_revenue():,.0f}",   GREEN)
        self.card_monthly = self._rev_card("Monthly", f"Rs {DB.monthly_revenue():,.0f}", ACCENT2)
        self.card_total   = self._rev_card("Total",   f"Rs {DB.total_revenue():,.0f}",   ACCENT)
        self.card_profit  = self._rev_card("Net Profit Today", f"Rs {DB.net_profit_today():,.0f}", YELLOW)
        for c in [self.card_today, self.card_monthly, self.card_total, self.card_profit]:
            rev_row.addWidget(c)
        root.addLayout(rev_row)

        hint = QLabel("Search by order number, customer, date, or waiter. Use filters below.")
        hint.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px;")
        root.addWidget(hint)

        frow1 = QHBoxLayout()
        frow1.setSpacing(10)

        oid_lbl = QLabel("Order #:")
        oid_lbl.setStyleSheet(f"color: {SUBTEXT}; font-weight: bold;")
        self.order_id_search = QLineEdit()
        self.order_id_search.setPlaceholderText("e.g. 5")
        self.order_id_search.setFixedHeight(40)
        self.order_id_search.setFixedWidth(120)
        self.order_id_search.returnPressed.connect(self.refresh)

        search_btn = make_btn("Find Order", ACCENT, TEXT, font_size=14)
        search_btn.setFixedHeight(40)
        search_btn.clicked.connect(self.refresh)

        clear_btn = make_btn("Clear", CARD2, TEXT, font_size=14)
        clear_btn.setFixedHeight(40)
        clear_btn.clicked.connect(self._clear_filters)

        frow1.addWidget(oid_lbl)
        frow1.addWidget(self.order_id_search)
        frow1.addWidget(search_btn)
        frow1.addWidget(clear_btn)
        frow1.addStretch()
        root.addLayout(frow1)

        frow = QHBoxLayout()
        frow.setSpacing(10)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search customer, date, waiter...")
        self.search.setFixedHeight(40)
        self.search.textChanged.connect(self.refresh)

        self.status_filter = QComboBox()
        self.status_filter.setFixedHeight(38)
        self.status_filter.setFixedWidth(150)
        self.status_filter.addItems(["All", "Active", "Completed", "Cancelled"])
        self.status_filter.currentTextChanged.connect(self.refresh)

        self.date_filter = QComboBox()
        self.date_filter.setFixedHeight(38)
        self.date_filter.setFixedWidth(150)
        self.date_filter.addItems(["All Dates", "Today", "This Month"])
        self.date_filter.currentTextChanged.connect(self.refresh)

        frow.addWidget(self.search, 3)
        frow.addWidget(self.status_filter)
        frow.addWidget(self.date_filter)
        root.addLayout(frow)

        self.tbl = QTableWidget()
        self.tbl.setColumnCount(8)
        self.tbl.setHorizontalHeaderLabels([
            "Order #", "Customer", "Waiter", "Items", "Discount", "Total", "Status", "Actions"
        ])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl.verticalHeader().setVisible(False)
        root.addWidget(self.tbl)

        self.refresh()

    def _rev_card(self, label, value, color):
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
        card._val = v
        return card

    def _clear_filters(self):
        self.order_id_search.clear()
        self.search.clear()
        self.status_filter.setCurrentIndex(0)
        self.date_filter.setCurrentIndex(0)
        self.refresh()

    def refresh(self):
        self.card_today._val.setText(f"Rs {DB.today_revenue():,.0f}")
        self.card_monthly._val.setText(f"Rs {DB.monthly_revenue():,.0f}")
        self.card_total._val.setText(f"Rs {DB.total_revenue():,.0f}")
        self.card_profit._val.setText(f"Rs {DB.net_profit_today():,.0f}")

        search      = self.search.text().strip()
        order_id    = self.order_id_search.text().strip()
        status_f    = self.status_filter.currentText()
        date_f      = self.date_filter.currentText()

        if order_id:
            try:
                order = DB.get_order_by_id(int(order_id))
            except ValueError:
                order = None
            orders = [order] if order else []
        elif search:
            orders = DB.search_orders(search)
        else:
            orders = DB.get_orders(200)

        if status_f != "All":
            orders = [o for o in orders if o["status"] == status_f]

        today = datetime.datetime.now().strftime("%d-%m-%Y")
        month = datetime.datetime.now().strftime("%m-%Y")
        if date_f == "Today":
            orders = [o for o in orders if o["date"] == today]
        elif date_f == "This Month":
            orders = [o for o in orders if o["date"].endswith(month)]

        self.tbl.setRowCount(len(orders))
        for r, o in enumerate(orders):
            self.tbl.setItem(r, 0, QTableWidgetItem(str(o["id"])))
            self.tbl.setItem(r, 1, QTableWidgetItem(o.get("customer_name") or "—"))
            self.tbl.setItem(r, 2, QTableWidgetItem(o.get("waiter", "") or "—"))
            self.tbl.setItem(r, 3, QTableWidgetItem(f"{len(o['items'])} items"))
            disc = o.get("discount", 0) or 0
            self.tbl.setItem(r, 4, QTableWidgetItem(f"Rs {disc:,.0f}" if disc else "—"))
            self.tbl.setItem(r, 5, QTableWidgetItem(f"Rs {o['total']:,.0f}"))

            si = QTableWidgetItem(o["status"])
            si.setForeground(QColor(
                GREEN  if o["status"] == "Completed" else
                RED    if o["status"] == "Cancelled"  else ACCENT
            ))
            self.tbl.setItem(r, 6, si)

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(4)
            oid = o["id"]

            btn_edit = make_btn("Edit", YELLOW, TEXT, pad="6px 10px", font_size=12)
            btn_edit.setToolTip("Edit Order")
            btn_edit.clicked.connect(lambda _, i=oid: self.edit_order(i))
            cl.addWidget(btn_edit)

            if o["status"] == "Active":
                btn_done = make_btn("Done", GREEN, pad="6px 10px", font_size=12)
                btn_cancel = make_btn("Cancel", RED, pad="6px 10px", font_size=12)
                btn_done.setToolTip("Complete Order")
                btn_cancel.setToolTip("Cancel Order")
                btn_done.clicked.connect(lambda _, i=oid: self.complete_order(i))
                btn_cancel.clicked.connect(lambda _, i=oid: self.cancel_order(i))
                cl.addWidget(btn_done)
                cl.addWidget(btn_cancel)

            btn_receipt = make_btn("Receipt", ACCENT2, TEXT, pad="6px 10px", font_size=12)
            btn_receipt.setToolTip("View / Print Receipt")
            btn_receipt.clicked.connect(lambda _, i=oid: self.show_receipt(i))
            cl.addWidget(btn_receipt)

            btn_delete = make_btn("Delete", RED, pad="6px 10px", font_size=12)
            btn_delete.setToolTip("Delete Order")
            btn_delete.clicked.connect(lambda _, i=oid: self.delete_order(i))
            cl.addWidget(btn_delete)

            self.tbl.setCellWidget(r, 7, cell)
            self.tbl.setRowHeight(r, 52)

    def edit_order(self, oid):
        order = DB.get_order_by_id(oid)
        if not order:
            return

        dlg = EditOrderDialog(order, self)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.saved_data
            updated = DB.update_order(
                oid,
                data["items"],
                data["note"],
                data["discount"],
                data["waiter"],
                data["customer_name"],
            )
            if updated:
                QMessageBox.information(self, "Updated", f"Order #{oid} has been updated!")
                self.refresh()
                if self.main_win:
                    self.main_win.refresh_all()

    def complete_order(self, oid):
        reply = QMessageBox.question(
            self, "Complete Order",
            f"Mark order #{oid} as complete?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            order = DB.complete_order(oid)
            if order:
                QMessageBox.information(
                    self, "Complete",
                    f"Order #{oid} complete!\nRevenue: Rs {order['total']:,.0f}"
                )
                self.refresh()
                if self.main_win:
                    self.main_win.refresh_all()

    def cancel_order(self, oid):
        reply = QMessageBox.question(
            self, "Cancel Order",
            f"Are you sure you want to cancel order #{oid}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            DB.cancel_order(oid)
            self.refresh()
            if self.main_win:
                self.main_win.refresh_all()

    def delete_order(self, oid):
        reply = QMessageBox.question(
            self, "Delete Order",
            f"Permanently delete order #{oid}? This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            if DB.delete_order(oid):
                QMessageBox.information(self, "Deleted", f"Order #{oid} has been deleted.")
                self.refresh()
                if self.main_win:
                    self.main_win.refresh_all()

    def show_receipt(self, oid):
        order = DB.get_order_by_id(oid)
        if order:
            show_receipt_dialog(self, order, auto_print=False)
