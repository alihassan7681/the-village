# pages/inventory.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QSpinBox, QLineEdit, QComboBox, QFrame,
    QDialog, QTextEdit, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, make_btn
from database.db import DB


class InventoryPage(QWidget):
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
        lbl = QLabel("📦  Inventory Management")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        ref = make_btn("🔄 Refresh", CARD2, TEXT)
        ref.clicked.connect(self.refresh)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(ref)
        root.addLayout(h)

        # ── Alert Banner ──────────────────────────────
        self.alert_lbl = QLabel("")
        self.alert_lbl.setWordWrap(True)
        root.addWidget(self.alert_lbl)

        # ── Stats ─────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.sc_total = self._stat("Total Items",     "0", ACCENT2)
        self.sc_good  = self._stat("Good Stock",      "0", GREEN)
        self.sc_low   = self._stat("Low Stock",       "0", YELLOW)
        self.sc_crit  = self._stat("Critical",        "0", RED)
        for w in [self.sc_total, self.sc_good, self.sc_low, self.sc_crit]:
            stats.addWidget(w)
        root.addLayout(stats)

        # ── Filters ───────────────────────────────────
        frow = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍 Search item...")
        self.search.setFixedHeight(38)
        self.search.textChanged.connect(self.refresh)

        self.cat_filter = QComboBox()
        self.cat_filter.setFixedHeight(38)
        self.cat_filter.setFixedWidth(170)
        self.cat_filter.currentTextChanged.connect(self.refresh)

        self.sort_filter = QComboBox()
        self.sort_filter.setFixedHeight(38)
        self.sort_filter.setFixedWidth(170)
        self.sort_filter.addItems(["Sort: Stock ↑", "Sort: Stock ↓", "Sort: Name", "Sort: Category"])
        self.sort_filter.currentTextChanged.connect(self.refresh)

        frow.addWidget(self.search, 3)
        frow.addWidget(self.cat_filter)
        frow.addWidget(self.sort_filter)
        root.addLayout(frow)

        # ── Table ─────────────────────────────────────
        self.tbl = QTableWidget()
        self.tbl.setColumnCount(7)
        self.tbl.setHorizontalHeaderLabels([
            "Item", "Category", "Price", "Cost", "Stock", "Status", "Update Stock"
        ])
        self.tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl.verticalHeader().setVisible(False)
        root.addWidget(self.tbl)

        self.refresh()

    def _stat(self, label, value, color):
        card = Card()
        card.setFixedHeight(60)
        lay = QHBoxLayout(card)
        lay.setContentsMargins(16, 8, 16, 8)
        l = QLabel(label)
        l.setStyleSheet(f"color: {SUBTEXT}; font-size: 12px; background: transparent; border: none;")
        v = QLabel(value)
        v.setStyleSheet(f"color: {color}; font-size: 20px; font-weight: bold; background: transparent; border: none;")
        lay.addWidget(l)
        lay.addStretch()
        lay.addWidget(v)
        card._v = v
        return card

    def refresh(self):
        cats = ["All"] + DB.get_menu_categories()
        cur  = self.cat_filter.currentText()
        self.cat_filter.blockSignals(True)
        self.cat_filter.clear()
        self.cat_filter.addItems(cats)
        if cur in cats:
            self.cat_filter.setCurrentText(cur)
        self.cat_filter.blockSignals(False)

        text   = self.search.text().lower()
        cat    = self.cat_filter.currentText()
        sort   = self.sort_filter.currentText()
        items  = DB.get_menu()

        if text:
            items = [m for m in items if text in m["name"].lower()]
        if cat != "All":
            items = [m for m in items if m["category"] == cat]

        if "Stock ↑" in sort:
            items.sort(key=lambda x: x["stock"])
        elif "Stock ↓" in sort:
            items.sort(key=lambda x: x["stock"], reverse=True)
        elif "Name" in sort:
            items.sort(key=lambda x: x["name"])
        elif "Category" in sort:
            items.sort(key=lambda x: x["category"])

        all_items = DB.get_menu()
        good  = sum(1 for m in all_items if m["stock"] >= 20)
        low   = sum(1 for m in all_items if 10 <= m["stock"] < 20)
        crit  = sum(1 for m in all_items if m["stock"] < 10)

        self.sc_total._v.setText(str(len(all_items)))
        self.sc_good._v.setText(str(good))
        self.sc_low._v.setText(str(low))
        self.sc_crit._v.setText(str(crit))

        critical_items = [m for m in all_items if m["stock"] < 10]
        if critical_items:
            names = ", ".join(m["name"] for m in critical_items[:5])
            self.alert_lbl.setText(f"🚨 Critical Stock: {names}")
            self.alert_lbl.setStyleSheet(
                f"color: {RED}; font-weight: bold; background: {RED}22; "
                f"border-radius: 8px; padding: 10px; border: 1px solid {RED}44;"
            )
        else:
            low_items = [m for m in all_items if m["stock"] < 20]
            if low_items:
                names = ", ".join(m["name"] for m in low_items[:5])
                self.alert_lbl.setText(f"⚠️ Low Stock: {names}")
                self.alert_lbl.setStyleSheet(
                    f"color: {YELLOW}; font-weight: bold; background: {YELLOW}22; "
                    f"border-radius: 8px; padding: 10px;"
                )
            else:
                self.alert_lbl.setText("✅ All items in good stock!")
                self.alert_lbl.setStyleSheet(
                    f"color: {GREEN}; font-weight: bold; padding: 10px;"
                )

        self.tbl.setRowCount(len(items))
        for r, m in enumerate(items):
            self.tbl.setItem(r, 0, QTableWidgetItem(m["name"]))
            self.tbl.setItem(r, 1, QTableWidgetItem(m["category"]))

            pi = QTableWidgetItem(f"Rs {m['price']:,.0f}")
            pi.setForeground(QColor(GREEN))
            self.tbl.setItem(r, 2, pi)

            ci = QTableWidgetItem(f"Rs {m.get('cost', 0):,.0f}")
            ci.setForeground(QColor(SUBTEXT))
            self.tbl.setItem(r, 3, ci)

            color = RED if m["stock"] < 10 else YELLOW if m["stock"] < 20 else GREEN
            si = QTableWidgetItem(str(m["stock"]))
            si.setForeground(QColor(color))
            si.setFont(QFont("Segoe UI", 12, QFont.Bold))
            self.tbl.setItem(r, 4, si)

            status = "🔴 Critical" if m["stock"] < 10 else "🟡 Low" if m["stock"] < 20 else "🟢 Good"
            sti = QTableWidgetItem(status)
            sti.setForeground(QColor(color))
            self.tbl.setItem(r, 5, sti)

            cell = QWidget()
            cl   = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(6)

            spin = QSpinBox()
            spin.setRange(0, 9999)
            spin.setValue(m["stock"])
            spin.setFixedWidth(80)
            spin.setFixedHeight(30)

            upd = make_btn("Update", ACCENT2, pad="4px 12px", font_size=11)
            mid = m["id"]
            upd.clicked.connect(lambda _, i=mid, s=spin: self._update_stock(i, s.value()))

            cl.addWidget(spin)
            cl.addWidget(upd)
            self.tbl.setCellWidget(r, 6, cell)
            self.tbl.setRowHeight(r, 50)

    def _update_stock(self, mid, value):
        DB.update_stock(mid, value)
        self.refresh()