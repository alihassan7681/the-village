# pages/menu.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit, QComboBox, QDialog, QDoubleSpinBox,
    QSpinBox, QTextEdit, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, make_btn
from database.db import DB


class MenuPage(QWidget):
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
        lbl = QLabel("🍽️  Menu Management")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        add_btn = make_btn("+ Add Item", ACCENT)
        add_btn.clicked.connect(self.add_item_dialog)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(add_btn)
        root.addLayout(h)

        # ── Filters ───────────────────────────────────
        frow = QHBoxLayout()
        frow.setSpacing(12)

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Search by name or category...")
        self.search.setFixedHeight(40)
        self.search.textChanged.connect(self.refresh)

        self.cat_filter = QComboBox()
        self.cat_filter.setFixedHeight(40)
        self.cat_filter.setFixedWidth(180)
        self.cat_filter.currentTextChanged.connect(self.refresh)

        self.stock_filter = QComboBox()
        self.stock_filter.setFixedHeight(40)
        self.stock_filter.setFixedWidth(150)
        self.stock_filter.addItems(["All Stock", "Low Stock", "Critical", "Good Stock"])
        self.stock_filter.currentTextChanged.connect(self.refresh)

        frow.addWidget(self.search, 3)
        frow.addWidget(self.cat_filter, 1)
        frow.addWidget(self.stock_filter, 1)
        root.addLayout(frow)

        # ── Stats Row ─────────────────────────────────
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)
        self.stat_total   = self._mini_stat("Total Items", "0", ACCENT)
        self.stat_low     = self._mini_stat("Low Stock",   "0", YELLOW)
        self.stat_crit    = self._mini_stat("Critical",    "0", RED)
        self.stat_cats    = self._mini_stat("Categories",  "0", ACCENT2)
        for w in [self.stat_total, self.stat_low, self.stat_crit, self.stat_cats]:
            stats_row.addWidget(w)
        root.addLayout(stats_row)

        # ── Table ─────────────────────────────────────
        self.tbl = QTableWidget()
        self.tbl.setColumnCount(8)
        self.tbl.setHorizontalHeaderLabels([
            "ID", "Name", "Category", "Price (Rs)", "Cost (Rs)", "Stock", "Status", "Actions"
        ])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl.verticalHeader().setVisible(False)
        root.addWidget(self.tbl)
        self.refresh()

    def _mini_stat(self, label, value, color):
        card = Card()
        card.setFixedHeight(56)
        lay = QHBoxLayout(card)
        lay.setContentsMargins(16, 8, 16, 8)
        lbl = QLabel(label)
        lbl.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px; background: transparent; border: none;")
        val = QLabel(value)
        val.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; background: transparent; border: none;")
        lay.addWidget(lbl)
        lay.addStretch()
        lay.addWidget(val)
        card._val_lbl = val
        return card

    def _update_mini_stat(self, card, value):
        card._val_lbl.setText(str(value))

    def _load_categories(self):
        cats = ["All"] + DB.get_menu_categories()
        current = self.cat_filter.currentText()
        self.cat_filter.blockSignals(True)
        self.cat_filter.clear()
        self.cat_filter.addItems(cats)
        if current in cats:
            self.cat_filter.setCurrentText(current)
        self.cat_filter.blockSignals(False)

    def refresh(self):
        self._load_categories()
        text   = self.search.text().lower()
        cat    = self.cat_filter.currentText()
        stock_f = self.stock_filter.currentText()

        items = DB.get_menu()

        if text:
            items = [m for m in items if text in m["name"].lower() or text in m["category"].lower()]
        if cat != "All":
            items = [m for m in items if m["category"] == cat]
        if stock_f == "Low Stock":
            items = [m for m in items if 10 <= m["stock"] < 20]
        elif stock_f == "Critical":
            items = [m for m in items if m["stock"] < 10]
        elif stock_f == "Good Stock":
            items = [m for m in items if m["stock"] >= 20]

        all_menu = DB.get_menu()
        self._update_mini_stat(self.stat_total, len(all_menu))
        self._update_mini_stat(self.stat_low,   sum(1 for m in all_menu if 10 <= m["stock"] < 20))
        self._update_mini_stat(self.stat_crit,  sum(1 for m in all_menu if m["stock"] < 10))
        self._update_mini_stat(self.stat_cats,  len(set(m["category"] for m in all_menu)))

        self.tbl.setRowCount(len(items))
        for r, m in enumerate(items):
            self.tbl.setItem(r, 0, QTableWidgetItem(str(m["id"])))
            self.tbl.setItem(r, 1, QTableWidgetItem(m["name"]))
            self.tbl.setItem(r, 2, QTableWidgetItem(m["category"]))

            price_item = QTableWidgetItem(f"Rs {m['price']:,.0f}")
            price_item.setForeground(QColor(GREEN))
            self.tbl.setItem(r, 3, price_item)

            cost_item = QTableWidgetItem(f"Rs {m.get('cost', 0):,.0f}")
            cost_item.setForeground(QColor(SUBTEXT))
            self.tbl.setItem(r, 4, cost_item)

            stock_item = QTableWidgetItem(str(m["stock"]))
            stock_item.setForeground(QColor(
                RED    if m["stock"] < 10  else
                YELLOW if m["stock"] < 20  else GREEN
            ))
            stock_item.setFont(QFont("Segoe UI", 11, QFont.Bold))
            self.tbl.setItem(r, 5, stock_item)

            if m["stock"] < 10:
                status, sc = "🔴 Critical", RED
            elif m["stock"] < 20:
                status, sc = "🟡 Low", YELLOW
            else:
                status, sc = "🟢 Good", GREEN
            si = QTableWidgetItem(status)
            si.setForeground(QColor(sc))
            self.tbl.setItem(r, 6, si)

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(6)
            edit   = make_btn("✏️ Edit",   ACCENT2, pad="4px 12px", font_size=11)
            delete = make_btn("🗑️ Delete", RED,     pad="4px 12px", font_size=11)
            mid = m["id"]
            edit.clicked.connect(lambda _, i=mid: self.edit_item(i))
            delete.clicked.connect(lambda _, i=mid: self.delete_item(i))
            cl.addWidget(edit)
            cl.addWidget(delete)
            self.tbl.setCellWidget(r, 7, cell)
            self.tbl.setRowHeight(r, 48)

    def _item_dialog(self, item=None):
        dlg = QDialog(self)
        dlg.setWindowTitle("Add Menu Item" if not item else "Edit Menu Item")
        dlg.setFixedSize(460, 440)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(14)

        title = QLabel("Add New Item" if not item else "Edit Item")
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {ACCENT};")
        lay.addWidget(title)

        from PyQt5.QtWidgets import QLineEdit as LE
        name  = LE(item["name"] if item else "")
        name.setPlaceholderText("Item Name")
        name.setFixedHeight(38)

        cat = QComboBox()
        cat.setFixedHeight(38)
        cats = ["Main Course", "Rice", "BBQ", "Bread", "Drinks",
                "Fast Food", "Dessert", "Soup", "Salad", "Snacks"]
        cat.addItems(cats)
        if item:
            cat.setCurrentText(item["category"])

        price = QDoubleSpinBox()
        price.setRange(0, 99999)
        price.setPrefix("Rs ")
        price.setFixedHeight(38)
        price.setValue(item["price"] if item else 0)

        cost = QDoubleSpinBox()
        cost.setRange(0, 99999)
        cost.setPrefix("Rs ")
        cost.setFixedHeight(38)
        cost.setValue(item.get("cost", 0) if item else 0)

        stock = QSpinBox()
        stock.setRange(0, 9999)
        stock.setFixedHeight(38)
        stock.setValue(item["stock"] if item else 0)

        desc = QTextEdit(item.get("description", "") if item else "")
        desc.setPlaceholderText("Description (optional)")
        desc.setFixedHeight(70)

        fields = [
            ("Name",        name),
            ("Category",    cat),
            ("Price",       price),
            ("Cost",        cost),
            ("Stock",       stock),
            ("Description", desc),
        ]
        for lbl_text, widget in fields:
            row = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFixedWidth(90)
            l.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px;")
            row.addWidget(l)
            row.addWidget(widget)
            lay.addLayout(row)

        btn_row = QHBoxLayout()
        save   = make_btn("💾 Save",   GREEN)
        cancel = make_btn("Cancel",    CARD2, TEXT)
        save.clicked.connect(dlg.accept)
        cancel.clicked.connect(dlg.reject)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        lay.addLayout(btn_row)

        if dlg.exec_():
            return {
                "name":        name.text().strip(),
                "category":    cat.currentText(),
                "price":       price.value(),
                "cost":        cost.value(),
                "stock":       stock.value(),
                "description": desc.toPlainText().strip(),
            }
        return None

    def add_item_dialog(self):
        data = self._item_dialog()
        if data and data["name"]:
            DB.add_menu_item(
                data["name"], data["category"],
                data["price"], data["stock"],
                data["cost"],  data["description"]
            )
            self.refresh()

    def edit_item(self, mid):
        item = next((m for m in DB.get_menu() if m["id"] == mid), None)
        if not item:
            return
        data = self._item_dialog(item)
        if data:
            DB.update_menu_item(
                mid, data["name"], data["category"],
                data["price"], data["stock"],
                data["cost"],  data["description"]
            )
            self.refresh()

    def delete_item(self, mid):
        item = next((m for m in DB.get_menu() if m["id"] == mid), None)
        name = item["name"] if item else f"#{mid}"
        reply = QMessageBox.question(
            self, "Delete Item",
            f"Are you sure you want to delete '{name}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            DB.delete_menu_item(mid)
            self.refresh()