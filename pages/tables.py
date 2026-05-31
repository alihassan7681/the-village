# pages/tables.py

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QScrollArea, QGridLayout, QFrame, QTabWidget,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QComboBox, QSpinBox, QLineEdit, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QFont
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, make_btn
from database.db import DB


class TableCard(QFrame):
    def __init__(self, table_data, on_click, parent=None):
        super().__init__(parent)
        self.table_data = table_data
        self.setFixedSize(170, 150)
        self.setCursor(Qt.PointingHandCursor)
        self._build(on_click)

    def _build(self, on_click):
        t = self.table_data
        is_available = t["status"] == "Available"
        color = GREEN if is_available else (YELLOW if t["status"] == "Reserved" else ACCENT)

        self.setStyleSheet(f"""
            QFrame {{
                background: {CARD};
                border-radius: 14px;
                border: 2px solid {color}55;
            }}
            QFrame:hover {{
                border: 2px solid {color};
                background: {CARD2};
            }}
        """)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(4)

        icon = QLabel("🟢" if is_available else "🟠" if t["status"] == "Occupied" else "🔵")
        icon.setStyleSheet("font-size: 22px; background: transparent; border: none;")

        name = QLabel(t["name"])
        name.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {TEXT}; background: transparent; border: none;")

        floor = QLabel(f"📍 {t.get('floor', 'Ground Floor')}")
        floor.setStyleSheet(f"font-size: 10px; color: {SUBTEXT}; background: transparent; border: none;")

        seats = QLabel(f"👤 {t['seats']} seats")
        seats.setStyleSheet(f"font-size: 11px; color: {SUBTEXT}; background: transparent; border: none;")

        status = QLabel(t["status"])
        status.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {color}; background: transparent; border: none;")

        lay.addWidget(icon)
        lay.addWidget(name)
        lay.addWidget(floor)
        lay.addWidget(seats)
        lay.addWidget(status)

        tid = t["id"]
        s   = t["status"]
        self.mousePressEvent = lambda e, i=tid, st=s: on_click(i, st)


class TablesPage(QWidget):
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
        lbl = QLabel("🪑  Table Management")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        ref = make_btn("🔄 Refresh", CARD2, TEXT)
        ref.clicked.connect(self.refresh)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(ref)
        root.addLayout(h)

        # ── Stats ─────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.lbl_total    = self._stat_chip("Total Tables",    "0", ACCENT2)
        self.lbl_avail    = self._stat_chip("Available",       "0", GREEN)
        self.lbl_occupied = self._stat_chip("Occupied",        "0", ACCENT)
        self.lbl_reserved = self._stat_chip("Reserved",        "0", YELLOW)
        for w in [self.lbl_total, self.lbl_avail, self.lbl_occupied, self.lbl_reserved]:
            stats.addWidget(w)
        stats.addStretch()
        root.addLayout(stats)

        # ── Legend ────────────────────────────────────
        leg = QHBoxLayout()
        for color, label in [(GREEN, "Available"), (ACCENT, "Occupied"), (YELLOW, "Reserved")]:
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 18px;")
            l = QLabel(label)
            l.setStyleSheet(f"color: {SUBTEXT}; margin-right: 16px;")
            leg.addWidget(dot)
            leg.addWidget(l)
        leg.addStretch()
        root.addLayout(leg)

        # ── Tabs ──────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabBar::tab {{ padding: 8px 20px; font-size: 13px; color: {SUBTEXT}; border-bottom: 2px solid transparent; }}
            QTabBar::tab:selected {{ color: {ACCENT}; border-bottom: 2px solid {ACCENT}; font-weight: bold; }}
            QTabWidget::pane {{ border: none; }}
        """)

        self.all_tab     = self._make_floor_tab("all")
        self.ground_tab  = self._make_floor_tab("Ground Floor")
        self.first_tab   = self._make_floor_tab("First Floor")
        self.vip_tab     = self._make_floor_tab("VIP Lounge")

        self.tabs.addTab(self.all_tab,    "All Tables")
        self.tabs.addTab(self.ground_tab, "Ground Floor")
        self.tabs.addTab(self.first_tab,  "First Floor")
        self.tabs.addTab(self.vip_tab,    "VIP Lounge")
        root.addWidget(self.tabs)

        self.refresh()

    def _stat_chip(self, label, value, color):
        card = Card()
        card.setFixedHeight(52)
        lay = QHBoxLayout(card)
        lay.setContentsMargins(14, 6, 14, 6)
        l = QLabel(label)
        l.setStyleSheet(f"color: {SUBTEXT}; font-size: 11px; background: transparent; border: none;")
        v = QLabel(value)
        v.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; background: transparent; border: none;")
        lay.addWidget(l)
        lay.addStretch()
        lay.addWidget(v)
        card._val = v
        return card

    def _make_floor_tab(self, floor):
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        grid = QGridLayout(container)
        grid.setSpacing(16)
        grid.setContentsMargins(4, 8, 4, 8)
        scroll.setWidget(container)
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(scroll)
        w._grid = grid
        return w

    def _populate_grid(self, grid, tables):
        while grid.count():
            item = grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for i, t in enumerate(tables):
            card = TableCard(t, self.on_table_click)
            grid.addWidget(card, i // 5, i % 5)

    def refresh(self):
        tables = DB.get_tables()
        avail    = sum(1 for t in tables if t["status"] == "Available")
        occupied = sum(1 for t in tables if t["status"] == "Occupied")
        reserved = sum(1 for t in tables if t["status"] == "Reserved")

        self.lbl_total._val.setText(str(len(tables)))
        self.lbl_avail._val.setText(str(avail))
        self.lbl_occupied._val.setText(str(occupied))
        self.lbl_reserved._val.setText(str(reserved))

        self._populate_grid(self.all_tab._grid, tables)
        self._populate_grid(self.ground_tab._grid, [t for t in tables if t.get("floor") == "Ground Floor"])
        self._populate_grid(self.first_tab._grid,  [t for t in tables if t.get("floor") == "First Floor"])
        self._populate_grid(self.vip_tab._grid,    [t for t in tables if t.get("floor") == "VIP Lounge"])

    def on_table_click(self, tid, current_status):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Table {tid} — Actions")
        dlg.setFixedSize(300, 220)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        info = QLabel(f"🪑 Table {tid}  •  Status: {current_status}")
        info.setStyleSheet(f"font-size: 13px; color: {SUBTEXT};")
        lay.addWidget(info)

        if current_status == "Available":
            btn_occ = make_btn("Mark Occupied", ACCENT)
            btn_res = make_btn("Mark Reserved", YELLOW, "black")
            btn_occ.clicked.connect(lambda: [DB.set_table_status(tid, "Occupied"), dlg.accept(), self.refresh()])
            btn_res.clicked.connect(lambda: [DB.set_table_status(tid, "Reserved"), dlg.accept(), self.refresh()])
            lay.addWidget(btn_occ)
            lay.addWidget(btn_res)
        else:
            btn_avail = make_btn("Mark Available", GREEN)
            btn_avail.clicked.connect(lambda: [DB.set_table_status(tid, "Available"), dlg.accept(), self.refresh()])
            lay.addWidget(btn_avail)

        cancel = make_btn("Cancel", CARD2, TEXT)
        cancel.clicked.connect(dlg.reject)
        lay.addWidget(cancel)
        dlg.exec_()