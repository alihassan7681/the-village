# pages/reservations.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QLineEdit, QComboBox, QSpinBox,
    QTextEdit, QMessageBox, QDateEdit, QTimeEdit,
    QFrame
)
from PyQt5.QtCore import Qt, QDate, QTime
from PyQt5.QtGui import QColor
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, make_btn
from database.db import DB


class ReservationsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(16)

        h = QHBoxLayout()
        lbl = QLabel("📅  Table Reservations")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        add_btn = make_btn("+ New Reservation", ACCENT)
        add_btn.clicked.connect(self.add_reservation_dialog)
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
        self.sc_upcoming  = self._chip("Upcoming",  "0", GREEN)
        self.sc_today     = self._chip("Today",     "0", ACCENT)
        self.sc_confirmed = self._chip("Confirmed", "0", ACCENT2)
        self.sc_cancelled = self._chip("Cancelled", "0", RED)
        for w in [self.sc_upcoming, self.sc_today, self.sc_confirmed, self.sc_cancelled]:
            stats.addWidget(w)
        stats.addStretch()
        root.addLayout(stats)

        # ── Filter ────────────────────────────────────
        frow = QHBoxLayout()
        self.date_filter = QComboBox()
        self.date_filter.setFixedHeight(38)
        self.date_filter.setFixedWidth(160)
        self.date_filter.addItems(["All", "Today", "Upcoming", "Past"])
        self.date_filter.currentTextChanged.connect(self.refresh)

        self.status_filter = QComboBox()
        self.status_filter.setFixedHeight(38)
        self.status_filter.setFixedWidth(160)
        self.status_filter.addItems(["All Status", "Confirmed", "Completed", "Cancelled"])
        self.status_filter.currentTextChanged.connect(self.refresh)

        frow.addWidget(QLabel("Filter:"))
        frow.addWidget(self.date_filter)
        frow.addWidget(self.status_filter)
        frow.addStretch()
        root.addLayout(frow)

        # ── Table ─────────────────────────────────────
        self.tbl = QTableWidget()
        self.tbl.setColumnCount(8)
        self.tbl.setHorizontalHeaderLabels([
            "Customer", "Phone", "Table", "Date", "Time", "People", "Status", "Actions"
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
        all_res   = DB.get_reservations()
        today_str = datetime.datetime.now().strftime("%d-%m-%Y")
        upcoming  = DB.get_upcoming_reservations()

        today_res  = [r for r in all_res if r["date"] == today_str]
        confirmed  = [r for r in all_res if r["status"] == "Confirmed"]
        cancelled  = [r for r in all_res if r["status"] == "Cancelled"]

        self.sc_upcoming._v.setText(str(len(upcoming)))
        self.sc_today._v.setText(str(len(today_res)))
        self.sc_confirmed._v.setText(str(len(confirmed)))
        self.sc_cancelled._v.setText(str(len(cancelled)))

        res = all_res
        date_f   = self.date_filter.currentText()
        status_f = self.status_filter.currentText()

        if date_f == "Today":
            res = [r for r in res if r["date"] == today_str]
        elif date_f == "Upcoming":
            res = upcoming
        elif date_f == "Past":
            res = [r for r in res if r["date"] < today_str]

        if status_f != "All Status":
            res = [r for r in res if r["status"] == status_f]

        self.tbl.setRowCount(len(res))
        for r, rv in enumerate(res):
            self.tbl.setItem(r, 0, QTableWidgetItem(rv["customer_name"]))
            self.tbl.setItem(r, 1, QTableWidgetItem(rv.get("phone", "")))
            self.tbl.setItem(r, 2, QTableWidgetItem(f"Table {rv['table_id']}"))
            self.tbl.setItem(r, 3, QTableWidgetItem(rv["date"]))
            self.tbl.setItem(r, 4, QTableWidgetItem(rv["time"]))
            self.tbl.setItem(r, 5, QTableWidgetItem(f"👤 {rv['people']}"))

            si = QTableWidgetItem(rv["status"])
            si.setForeground(QColor(
                GREEN  if rv["status"] == "Confirmed"  else
                ACCENT2 if rv["status"] == "Completed" else
                RED    if rv["status"] == "Cancelled"   else SUBTEXT
            ))
            self.tbl.setItem(r, 6, si)

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(4)
            rid = rv["id"]

            if rv["status"] == "Confirmed":
                done = make_btn("✅", GREEN,  pad="4px 8px", font_size=11)
                done.setToolTip("Mark Completed")
                done.clicked.connect(lambda _, i=rid: self._set_status(i, "Completed"))
                cl.addWidget(done)

                cancel = make_btn("❌", RED, pad="4px 8px", font_size=11)
                cancel.setToolTip("Cancel Reservation")
                cancel.clicked.connect(lambda _, i=rid: self._set_status(i, "Cancelled"))
                cl.addWidget(cancel)

            delete = make_btn("🗑️", CARD2, TEXT, pad="4px 8px", font_size=11)
            delete.clicked.connect(lambda _, i=rid: self.delete_reservation(i))
            cl.addWidget(delete)

            self.tbl.setCellWidget(r, 7, cell)
            self.tbl.setRowHeight(r, 48)

    def _set_status(self, rid, status):
        DB.update_reservation_status(rid, status)
        self.refresh()

    def delete_reservation(self, rid):
        reply = QMessageBox.question(
            self, "Delete", "Delete this reservation?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            DB.delete_reservation(rid)
            self.refresh()

    def add_reservation_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("New Reservation")
        dlg.setFixedSize(440, 420)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        title = QLabel("📅 New Table Reservation")
        title.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {ACCENT};")
        lay.addWidget(title)

        name = QLineEdit()
        name.setPlaceholderText("Customer Name")
        name.setFixedHeight(36)

        phone = QLineEdit()
        phone.setPlaceholderText("Phone Number")
        phone.setFixedHeight(36)

        table_cb = QComboBox()
        table_cb.setFixedHeight(36)
        for t in DB.get_tables():
            table_cb.addItem(f"Table {t['id']} — {t.get('floor','')} ({t['seats']} seats)", t["id"])

        date_edit = QDateEdit()
        date_edit.setCalendarPopup(True)
        date_edit.setDate(QDate.currentDate())
        date_edit.setFixedHeight(36)

        time_edit = QTimeEdit()
        time_edit.setTime(QTime(19, 0))
        time_edit.setFixedHeight(36)

        people = QSpinBox()
        people.setRange(1, 20)
        people.setValue(2)
        people.setFixedHeight(36)

        note = QLineEdit()
        note.setPlaceholderText("Special note (optional)")
        note.setFixedHeight(36)

        fields = [
            ("Name",    name),
            ("Phone",   phone),
            ("Table",   table_cb),
            ("Date",    date_edit),
            ("Time",    time_edit),
            ("People",  people),
            ("Note",    note),
        ]
        for lbl_text, widget in fields:
            row = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFixedWidth(70)
            l.setStyleSheet(f"color: {SUBTEXT};")
            row.addWidget(l)
            row.addWidget(widget)
            lay.addLayout(row)

        btn_row = QHBoxLayout()
        save   = make_btn("💾 Book Table", GREEN)
        cancel = make_btn("Cancel", CARD2, TEXT)
        save.clicked.connect(dlg.accept)
        cancel.clicked.connect(dlg.reject)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        lay.addLayout(btn_row)

        if dlg.exec_() and name.text().strip():
            tid      = table_cb.currentData()
            date_str = date_edit.date().toString("dd-MM-yyyy")
            time_str = time_edit.time().toString("hh:mm")
            DB.add_reservation(
                name.text().strip(), phone.text().strip(),
                tid, date_str, time_str,
                people.value(), note.text().strip()
            )
            self.refresh()