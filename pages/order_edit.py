# pages/order_edit.py
"""Shared order edit dialog for Orders and Billing pages."""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit, QComboBox, QMessageBox,
    QDoubleSpinBox, QTextEdit, QSpinBox
)
from config.theme import ACCENT2, GREEN, RED, TEXT, CARD, CARD2
from config.theme import make_btn
from database.db import DB


class EditOrderDialog(QDialog):
    def __init__(self, order, parent=None):
        super().__init__(parent)
        self.order = order
        self.items = []
        for item in order["items"]:
            menu = next((m for m in DB.get_menu() if m["name"] == item["name"]), None)
            self.items.append({
                "id":    menu["id"] if menu else None,
                "name":  item["name"],
                "price": item["price"],
                "qty":   item["qty"],
            })
        self.setWindowTitle(f"Edit Order #{order['id']}")
        self.setMinimumSize(520, 520)
        self.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        self.saved_data = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(10)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Customer:"))
        self.customer_edit = QLineEdit(self.order.get("customer_name") or "")
        self.customer_edit.setFixedHeight(36)
        row1.addWidget(self.customer_edit)
        lay.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Waiter:"))
        self.waiter_cb = QComboBox()
        self.waiter_cb.setFixedHeight(36)
        self.waiter_cb.addItem("-- Select Waiter --")
        for s in DB.get_active_staff():
            if s["role"] in ("Waiter", "Manager", "Cashier"):
                self.waiter_cb.addItem(s["name"])
        current_waiter = self.order.get("waiter") or ""
        idx = self.waiter_cb.findText(current_waiter)
        if idx >= 0:
            self.waiter_cb.setCurrentIndex(idx)
        row2.addWidget(self.waiter_cb)
        lay.addLayout(row2)

        self.items_tbl = QTableWidget()
        self.items_tbl.setColumnCount(4)
        self.items_tbl.setHorizontalHeaderLabels(["Item", "Qty", "Price", ""])
        self.items_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.items_tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.items_tbl.verticalHeader().setVisible(False)
        lay.addWidget(self.items_tbl)

        add_row = QHBoxLayout()
        self.add_item_cb = QComboBox()
        self.add_item_cb.setFixedHeight(36)
        for m in DB.get_menu():
            self.add_item_cb.addItem(f"{m['name']} — Rs {m['price']:,.0f}", m["id"])
        add_btn = make_btn("+ Add Item", ACCENT2, TEXT)
        add_btn.clicked.connect(self._add_item)
        add_row.addWidget(self.add_item_cb, 3)
        add_row.addWidget(add_btn)
        lay.addLayout(add_row)

        disc_row = QHBoxLayout()
        disc_row.addWidget(QLabel("Discount (Rs):"))
        self.discount_spin = QDoubleSpinBox()
        self.discount_spin.setRange(0, 99999)
        self.discount_spin.setValue(self.order.get("discount", 0) or 0)
        self.discount_spin.valueChanged.connect(self._refresh_items_table)
        disc_row.addWidget(self.discount_spin)
        lay.addLayout(disc_row)

        lay.addWidget(QLabel("Note:"))
        self.note_edit = QTextEdit()
        self.note_edit.setPlainText(self.order.get("note") or "")
        self.note_edit.setFixedHeight(60)
        lay.addWidget(self.note_edit)

        self.total_lbl = QLabel()
        self.total_lbl.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {GREEN};")
        lay.addWidget(self.total_lbl)

        btn_row = QHBoxLayout()
        save_btn = make_btn("Save Changes", GREEN, TEXT)
        save_btn.clicked.connect(self._save)
        cancel_btn = make_btn("Close", CARD2, TEXT)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(save_btn)
        btn_row.addWidget(cancel_btn)
        lay.addLayout(btn_row)

        self._refresh_items_table()

    def _refresh_items_table(self):
        self.items_tbl.setRowCount(len(self.items))
        for r, item in enumerate(self.items):
            line_total = item["price"] * item["qty"]
            self.items_tbl.setItem(r, 0, QTableWidgetItem(item["name"]))

            qty_spin = QSpinBox()
            qty_spin.setRange(1, 99)
            qty_spin.setValue(item["qty"])
            idx = r
            qty_spin.valueChanged.connect(lambda v, i=idx: self._change_qty(i, v))
            self.items_tbl.setCellWidget(r, 1, qty_spin)

            self.items_tbl.setItem(r, 2, QTableWidgetItem(f"Rs {line_total:,.0f}"))
            rm = make_btn("X", RED, pad="3px 8px", font_size=11)
            rm.clicked.connect(lambda _, i=idx: self._remove_item(i))
            self.items_tbl.setCellWidget(r, 3, rm)
            self.items_tbl.setRowHeight(r, 40)

        discount = self.discount_spin.value()
        subtotal = sum(i["price"] * i["qty"] for i in self.items)
        total = max(0, subtotal - discount)
        self.total_lbl.setText(f"Total: Rs {total:,.0f}")

    def _change_qty(self, idx, qty):
        if 0 <= idx < len(self.items):
            self.items[idx]["qty"] = qty
            self._refresh_items_table()

    def _remove_item(self, idx):
        if 0 <= idx < len(self.items):
            self.items.pop(idx)
            self._refresh_items_table()

    def _add_item(self):
        mid = self.add_item_cb.currentData()
        menu = next((m for m in DB.get_menu() if m["id"] == mid), None)
        if not menu:
            return
        for item in self.items:
            if item["id"] == mid:
                item["qty"] += 1
                self._refresh_items_table()
                return
        self.items.append({
            "id":    menu["id"],
            "name":  menu["name"],
            "price": menu["price"],
            "qty":   1,
        })
        self._refresh_items_table()

    def _save(self):
        if not self.items:
            QMessageBox.warning(self, "Error", "Order must have at least one item!")
            return
        customer_name = self.customer_edit.text().strip()
        if not customer_name:
            QMessageBox.warning(self, "Error", "Customer name is required!")
            return
        self.saved_data = {
            "items": self.items,
            "note": self.note_edit.toPlainText().strip(),
            "discount": self.discount_spin.value(),
            "waiter": self.waiter_cb.currentText() if self.waiter_cb.currentIndex() > 0 else "",
            "customer_name": customer_name,
        }
        self.accept()
