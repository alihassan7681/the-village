# pages/customers.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QLineEdit, QTextEdit, QMessageBox,
    QFrame, QTabWidget, QScrollArea
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, make_btn
from database.db import DB


class CustomersPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(16)

        h = QHBoxLayout()
        lbl = QLabel("👥  Customer Management")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        add_btn = make_btn("+ Add Customer", ACCENT)
        add_btn.clicked.connect(self.add_customer_dialog)
        ref = make_btn("🔄 Refresh", CARD2, TEXT)
        ref.clicked.connect(self.refresh)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(ref)
        h.addWidget(add_btn)
        root.addLayout(h)

        # ── Stats ─────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.sc_total  = self._chip("Total Customers", "0", ACCENT2)
        self.sc_vip    = self._chip("VIP Customers",   "0", YELLOW)
        self.sc_spent  = self._chip("Total Spent",     "Rs 0", GREEN)
        for w in [self.sc_total, self.sc_vip, self.sc_spent]:
            stats.addWidget(w)
        stats.addStretch()
        root.addLayout(stats)

        # ── Search ────────────────────────────────────
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Search by name or phone...")
        self.search.setFixedHeight(38)
        self.search.textChanged.connect(self.refresh)
        root.addWidget(self.search)

        # ── Table ─────────────────────────────────────
        self.tbl = QTableWidget()
        self.tbl.setColumnCount(8)
        self.tbl.setHorizontalHeaderLabels([
            "Name", "Phone", "Email", "Address",
            "Visits", "Total Spent", "Tier", "Actions"
        ])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl.verticalHeader().setVisible(False)
        root.addWidget(self.tbl)

        self.refresh()

    def _chip(self, label, value, color):
        card = Card()
        card.setFixedHeight(60)
        lay = QHBoxLayout(card)
        lay.setContentsMargins(16, 8, 16, 8)
        l = QLabel(label)
        l.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px; background: transparent; border: none;")
        v = QLabel(value)
        v.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; background: transparent; border: none;")
        lay.addWidget(l)
        lay.addStretch()
        lay.addWidget(v)
        card._v = v
        return card

    def refresh(self):
        query     = self.search.text().strip()
        customers = DB.search_customers(query) if query else DB.get_customers()
        vip       = DB.get_vip_customers()
        total_spent = sum(c["total_spent"] for c in DB.get_customers())

        self.sc_total._v.setText(str(len(DB.get_customers())))
        self.sc_vip._v.setText(str(len(vip)))
        self.sc_spent._v.setText(f"Rs {total_spent:,.0f}")

        self.tbl.setRowCount(len(customers))
        for r, c in enumerate(customers):
            self.tbl.setItem(r, 0, QTableWidgetItem(c["name"]))
            self.tbl.setItem(r, 1, QTableWidgetItem(c.get("phone", "")))
            self.tbl.setItem(r, 2, QTableWidgetItem(c.get("email", "") or "—"))
            self.tbl.setItem(r, 3, QTableWidgetItem(c.get("address", "") or "—"))

            vi = QTableWidgetItem(str(c["total_visits"]))
            vi.setForeground(QColor(ACCENT2))
            self.tbl.setItem(r, 4, vi)

            sp = QTableWidgetItem(f"Rs {c['total_spent']:,.0f}")
            sp.setForeground(QColor(GREEN))
            self.tbl.setItem(r, 5, sp)

            if c["total_spent"] >= 20000:
                tier, tc = "👑 Platinum", YELLOW
            elif c["total_spent"] >= 10000:
                tier, tc = "⭐ Gold", ACCENT
            elif c["total_spent"] >= 5000:
                tier, tc = "🥈 Silver", ACCENT2
            else:
                tier, tc = "🆕 New", SUBTEXT
            ti = QTableWidgetItem(tier)
            ti.setForeground(QColor(tc))
            self.tbl.setItem(r, 6, ti)

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(4)
            cid = c["id"]

            view   = make_btn("👁️",  ACCENT2, pad="4px 8px", font_size=11)
            edit   = make_btn("✏️",  ACCENT,  pad="4px 8px", font_size=11)
            delete = make_btn("🗑️",  RED,     pad="4px 8px", font_size=11)

            view.setToolTip("View History")
            edit.setToolTip("Edit Customer")
            delete.setToolTip("Delete Customer")

            view.clicked.connect(lambda _, i=cid: self.view_history(i))
            edit.clicked.connect(lambda _, i=cid: self.edit_customer(i))
            delete.clicked.connect(lambda _, i=cid: self.delete_customer(i))

            cl.addWidget(view)
            cl.addWidget(edit)
            cl.addWidget(delete)
            self.tbl.setCellWidget(r, 7, cell)
            self.tbl.setRowHeight(r, 48)

    def _customer_dialog(self, customer=None):
        dlg = QDialog(self)
        dlg.setWindowTitle("Add Customer" if not customer else "Edit Customer")
        dlg.setFixedSize(420, 360)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        title = QLabel("Add New Customer" if not customer else "Edit Customer")
        title.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {ACCENT};")
        lay.addWidget(title)

        name    = QLineEdit(customer["name"]              if customer else "")
        phone   = QLineEdit(customer.get("phone", "")     if customer else "")
        email   = QLineEdit(customer.get("email", "")     if customer else "")
        address = QLineEdit(customer.get("address", "")   if customer else "")
        note    = QLineEdit(customer.get("note", "")      if customer else "")

        for w in [name, phone, email, address, note]:
            w.setFixedHeight(36)

        name.setPlaceholderText("Full Name")
        phone.setPlaceholderText("Phone Number")
        email.setPlaceholderText("Email (optional)")
        address.setPlaceholderText("Address (optional)")
        note.setPlaceholderText("Note (optional)")

        for lbl_text, widget in [
            ("Name",    name),
            ("Phone",   phone),
            ("Email",   email),
            ("Address", address),
            ("Note",    note),
        ]:
            row = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFixedWidth(70)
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

        if dlg.exec_():
            return {
                "name":    name.text().strip(),
                "phone":   phone.text().strip(),
                "email":   email.text().strip(),
                "address": address.text().strip(),
                "note":    note.text().strip(),
            }
        return None

    def add_customer_dialog(self):
        data = self._customer_dialog()
        if data and data["name"]:
            DB.add_customer(data["name"], data["phone"],
                            data["email"], data["address"], data["note"])
            self.refresh()

    def edit_customer(self, cid):
        customer = next((c for c in DB.get_customers() if c["id"] == cid), None)
        if not customer:
            return
        data = self._customer_dialog(customer)
        if data:
            DB.update_customer(cid, data["name"], data["phone"],
                               data["email"], data["address"], data["note"])
            self.refresh()

    def delete_customer(self, cid):
        reply = QMessageBox.question(
            self, "Delete Customer",
            "Are you sure you want to delete this customer?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            DB.delete_customer(cid)
            self.refresh()

    def view_history(self, cid):
        customer = next((c for c in DB.get_customers() if c["id"] == cid), None)
        if not customer:
            return
        orders = DB.get_customer_orders(cid)

        dlg = QDialog(self)
        dlg.setWindowTitle(f"Order History — {customer['name']}")
        dlg.setFixedSize(560, 480)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(10)

        info = QLabel(
            f"👤 {customer['name']}   📞 {customer['phone']}   "
            f"🛒 {customer['total_visits']} visits   💰 Rs {customer['total_spent']:,.0f} spent"
        )
        info.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px;")
        lay.addWidget(info)

        tbl = QTableWidget()
        tbl.setColumnCount(5)
        tbl.setHorizontalHeaderLabels(["Order #", "Date", "Items", "Total", "Status"])
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        tbl.verticalHeader().setVisible(False)
        tbl.setRowCount(len(orders))

        for r, o in enumerate(orders):
            tbl.setItem(r, 0, QTableWidgetItem(str(o["id"])))
            tbl.setItem(r, 1, QTableWidgetItem(f"{o['date']} {o['time']}"))
            tbl.setItem(r, 2, QTableWidgetItem(f"{len(o['items'])} items"))
            ti = QTableWidgetItem(f"Rs {o['total']:,.0f}")
            ti.setForeground(QColor(GREEN))
            tbl.setItem(r, 3, ti)
            si = QTableWidgetItem(o["status"])
            si.setForeground(QColor(GREEN if o["status"] == "Completed" else
                                    RED if o["status"] == "Cancelled" else ACCENT))
            tbl.setItem(r, 4, si)
            tbl.setRowHeight(r, 38)

        lay.addWidget(tbl)
        close = make_btn("Close", CARD2, TEXT)
        close.clicked.connect(dlg.close)
        lay.addWidget(close)
        dlg.exec_()