# pages/staff.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QLineEdit, QComboBox, QDoubleSpinBox,
    QTextEdit, QMessageBox, QDateEdit, QTabWidget,
    QFrame, QGridLayout, QSpinBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QColor, QFont
from config.theme import (
    ACCENT, ACCENT2, GREEN, RED, YELLOW,
    TEXT, SUBTEXT, CARD, CARD2, BORDER
)
from config.theme import Card, StatCard, make_btn
from database.db import DB


class StaffPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(16)

        h = QHBoxLayout()
        lbl = QLabel("👨‍💼  Staff Management")
        lbl.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {TEXT};")
        add_btn = make_btn("+ Add Staff", ACCENT)
        add_btn.clicked.connect(self.add_staff_dialog)
        h.addWidget(lbl)
        h.addStretch()
        h.addWidget(add_btn)
        root.addLayout(h)

        # ── Stats ─────────────────────────────────────
        stats = QHBoxLayout()
        stats.setSpacing(12)
        self.sc_total   = self._chip("Total Staff",    "0", ACCENT2)
        self.sc_active  = self._chip("Active",         "0", GREEN)
        self.sc_salary  = self._chip("Monthly Salary", "Rs 0", YELLOW)
        for w in [self.sc_total, self.sc_active, self.sc_salary]:
            stats.addWidget(w)
        stats.addStretch()
        root.addLayout(stats)

        # ── Tabs ──────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabBar::tab {{ padding: 8px 20px; color: {SUBTEXT}; border-bottom: 2px solid transparent; }}
            QTabBar::tab:selected {{ color: {ACCENT}; border-bottom: 2px solid {ACCENT}; font-weight: bold; }}
            QTabWidget::pane {{ border: none; }}
        """)

        self.staff_tab      = self._build_staff_tab()
        self.attendance_tab = self._build_attendance_tab()
        self.tabs.addTab(self.staff_tab,      "👥 Staff List")
        self.tabs.addTab(self.attendance_tab, "📅 Attendance")
        root.addWidget(self.tabs)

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

    def _build_staff_tab(self):
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 10, 0, 0)
        lay.setSpacing(10)

        # Search
        self.staff_search = QLineEdit()
        self.staff_search.setPlaceholderText("🔍 Search staff...")
        self.staff_search.setFixedHeight(38)
        self.staff_search.textChanged.connect(self._refresh_staff_table)
        lay.addWidget(self.staff_search)

        self.staff_tbl = QTableWidget()
        self.staff_tbl.setColumnCount(8)
        self.staff_tbl.setHorizontalHeaderLabels([
            "ID", "Name", "Role", "Phone", "Salary", "Joined", "Status", "Actions"
        ])
        self.staff_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.staff_tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.staff_tbl.setSelectionBehavior(QTableWidget.SelectRows)
        self.staff_tbl.verticalHeader().setVisible(False)
        lay.addWidget(self.staff_tbl)
        return w

    def _build_attendance_tab(self):
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 10, 0, 0)
        lay.setSpacing(10)

        top = QHBoxLayout()
        self.att_date = QDateEdit()
        self.att_date.setCalendarPopup(True)
        self.att_date.setDate(QDate.currentDate())
        self.att_date.setFixedHeight(38)
        self.att_date.setFixedWidth(160)
        self.att_date.dateChanged.connect(self._refresh_attendance)

        mark_all_present = make_btn("✅ Mark All Present", GREEN, pad="6px 14px")
        mark_all_present.clicked.connect(self._mark_all_present)

        top.addWidget(QLabel("Date:"))
        top.addWidget(self.att_date)
        top.addWidget(mark_all_present)
        top.addStretch()
        lay.addLayout(top)

        self.att_tbl = QTableWidget()
        self.att_tbl.setColumnCount(5)
        self.att_tbl.setHorizontalHeaderLabels(["Name", "Role", "Status", "Note", "Action"])
        self.att_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.att_tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.att_tbl.verticalHeader().setVisible(False)
        lay.addWidget(self.att_tbl)
        return w

    def refresh(self):
        staff = DB.get_staff()
        active = [s for s in staff if s["status"] == "Active"]
        self.sc_total._v.setText(str(len(staff)))
        self.sc_active._v.setText(str(len(active)))
        self.sc_salary._v.setText(f"Rs {DB.get_monthly_salary_expense():,.0f}")
        self._refresh_staff_table()
        self._refresh_attendance()

    def _refresh_staff_table(self):
        query = self.staff_search.text().lower() if hasattr(self, 'staff_search') else ""
        staff = DB.get_staff()
        if query:
            staff = [s for s in staff if query in s["name"].lower() or query in s["role"].lower()]

        self.staff_tbl.setRowCount(len(staff))
        for r, s in enumerate(staff):
            self.staff_tbl.setItem(r, 0, QTableWidgetItem(str(s["id"])))
            self.staff_tbl.setItem(r, 1, QTableWidgetItem(s["name"]))
            self.staff_tbl.setItem(r, 2, QTableWidgetItem(s["role"]))
            self.staff_tbl.setItem(r, 3, QTableWidgetItem(s.get("phone", "")))
            sal = QTableWidgetItem(f"Rs {s['salary']:,.0f}")
            sal.setForeground(QColor(GREEN))
            self.staff_tbl.setItem(r, 4, sal)
            self.staff_tbl.setItem(r, 5, QTableWidgetItem(s.get("joined", "")))
            status_item = QTableWidgetItem(s["status"])
            status_item.setForeground(QColor(GREEN if s["status"] == "Active" else RED))
            self.staff_tbl.setItem(r, 6, status_item)

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(4)
            sid = s["id"]
            edit = make_btn("✏️", ACCENT2, pad="4px 8px", font_size=11)
            toggle = make_btn(
                "🔴" if s["status"] == "Active" else "🟢",
                CARD2, TEXT, pad="4px 8px", font_size=11
            )
            delete = make_btn("🗑️", RED, pad="4px 8px", font_size=11)
            # wire actions
            edit.clicked.connect(lambda _, i=sid: self.edit_staff(i))
            toggle.clicked.connect(lambda _, i=sid: self._toggle_status(i))
            delete.clicked.connect(lambda _, i=sid: self.delete_staff(i))

            cl.addWidget(edit)
            cl.addWidget(toggle)
            cl.addWidget(delete)
            self.staff_tbl.setCellWidget(r, 7, cell)
            self.staff_tbl.setRowHeight(r, 48)

    def add_staff_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Add Staff")
        dlg.setFixedSize(480, 420)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        title_lbl = QLabel("👨‍💼 Add New Staff")
        title_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {ACCENT};")
        lay.addWidget(title_lbl)

        name = QLineEdit()
        name.setPlaceholderText("Full Name")
        name.setFixedHeight(36)

        role = QComboBox()
        role.setFixedHeight(36)
        role.addItems(["Manager", "Waiter", "Head Chef", "Chef", "Cashier", "Cleaner", "Guard", "Other"])

        phone = QLineEdit()
        phone.setPlaceholderText("Phone")
        phone.setFixedHeight(36)

        salary = QDoubleSpinBox()
        salary.setRange(0, 9999999)
        salary.setPrefix("Rs ")
        salary.setFixedHeight(36)

        joined = QDateEdit()
        joined.setCalendarPopup(True)
        joined.setDate(QDate.currentDate())
        joined.setFixedHeight(36)

        address = QLineEdit()
        address.setPlaceholderText("Address (optional)")
        address.setFixedHeight(36)

        fields = [
            ("Name", name),
            ("Role", role),
            ("Phone", phone),
            ("Salary", salary),
            ("Joined", joined),
            ("Address", address),
        ]
        for lbl_text, widget in fields:
            row = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFixedWidth(90)
            l.setStyleSheet(f"color: {SUBTEXT};")
            row.addWidget(l)
            row.addWidget(widget)
            lay.addLayout(row)

        btn_row = QHBoxLayout()
        save = make_btn("💾 Save", GREEN)
        cancel = make_btn("Cancel", CARD2, TEXT)
        save.clicked.connect(dlg.accept)
        cancel.clicked.connect(dlg.reject)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        lay.addLayout(btn_row)

        if dlg.exec_() and name.text().strip():
            DB.add_staff(
                name.text().strip(), role.currentText(), phone.text().strip(),
                salary.value(), joined.date().toString("yyyy-MM-dd"), address.text().strip()
            )
            self.refresh()

    def edit_staff(self, sid):
        staff = next((s for s in DB.get_staff() if s["id"] == sid), None)
        if not staff:
            return
        dlg = QDialog(self)
        dlg.setWindowTitle("Edit Staff")
        dlg.setFixedSize(480, 420)
        dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        title_lbl = QLabel("✏️ Edit Staff")
        title_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {ACCENT};")
        lay.addWidget(title_lbl)

        name = QLineEdit(staff["name"])
        name.setFixedHeight(36)
        role = QComboBox()
        role.setFixedHeight(36)
        roles = ["Manager", "Waiter", "Head Chef", "Chef", "Cashier", "Cleaner", "Guard", "Other"]
        role.addItems(roles)
        if staff.get("role") in roles:
            role.setCurrentText(staff.get("role"))

        phone = QLineEdit(staff.get("phone", ""))
        phone.setFixedHeight(36)
        salary = QDoubleSpinBox()
        salary.setRange(0, 9999999)
        salary.setPrefix("Rs ")
        salary.setFixedHeight(36)
        salary.setValue(staff.get("salary", 0))
        joined = QDateEdit()
        joined.setCalendarPopup(True)
        try:
            dt = QDate.fromString(staff.get("joined", ""), "yyyy-MM-dd")
            if dt.isValid():
                joined.setDate(dt)
        except Exception:
            pass
        joined.setFixedHeight(36)

        address = QLineEdit(staff.get("address", ""))
        address.setFixedHeight(36)

        fields = [
            ("Name", name),
            ("Role", role),
            ("Phone", phone),
            ("Salary", salary),
            ("Joined", joined),
            ("Address", address),
        ]
        for lbl_text, widget in fields:
            row = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFixedWidth(90)
            l.setStyleSheet(f"color: {SUBTEXT};")
            row.addWidget(l)
            row.addWidget(widget)
            lay.addLayout(row)

        btn_row = QHBoxLayout()
        save = make_btn("💾 Save", GREEN)
        cancel = make_btn("Cancel", CARD2, TEXT)
        save.clicked.connect(dlg.accept)
        cancel.clicked.connect(dlg.reject)
        btn_row.addWidget(cancel)
        btn_row.addWidget(save)
        lay.addLayout(btn_row)

        if dlg.exec_() and name.text().strip():
            DB.update_staff(sid, name.text().strip(), role.currentText(), phone.text().strip(), salary.value(), address.text().strip())
            self.refresh()

    def delete_staff(self, sid):
        reply = QMessageBox.question(self, "Delete Staff", "Delete this staff member?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            DB.delete_staff(sid)
            self.refresh()

    def _toggle_status(self, sid):
        DB.toggle_staff_status(sid)
        self.refresh()

    # ── Attendance helpers
    def _refresh_attendance(self):
        date_str = self.att_date.date().toString("dd-MM-yyyy")
        staff = DB.get_staff()
        att = DB.get_attendance_by_date(date_str)
        att_map = {a['staff_id']:(a['status'], a.get('note','')) for a in att}

        self.att_tbl.setRowCount(len(staff))
        for r, s in enumerate(staff):
            self.att_tbl.setItem(r, 0, QTableWidgetItem(s['name']))
            self.att_tbl.setItem(r, 1, QTableWidgetItem(s['role']))

            status_cb = QComboBox()
            status_cb.addItems(["Present", "Absent", "Leave", "On Duty"])
            cur_status, cur_note = att_map.get(s['id'], ("Present", ""))
            if cur_status in ["Present", "Absent", "Leave", "On Duty"]:
                status_cb.setCurrentText(cur_status)

            note_le = QLineEdit(cur_note)
            note_le.setFixedHeight(30)

            save_btn = make_btn("Save", ACCENT2)
            save_btn.clicked.connect(lambda _, sid=s['id'], cb=status_cb, nl=note_le: self._save_attendance(sid, cb.currentText(), nl.text()))

            cell = QWidget()
            cl = QHBoxLayout(cell)
            cl.setContentsMargins(4, 2, 4, 2)
            cl.setSpacing(6)
            cl.addWidget(status_cb)
            cl.addWidget(note_le)
            cl.addWidget(save_btn)

            self.att_tbl.setCellWidget(r, 2, cell)
            self.att_tbl.setRowHeight(r, 44)

    def _save_attendance(self, staff_id, status, note):
        date_str = self.att_date.date().toString("dd-MM-yyyy")
        DB.mark_attendance(staff_id, date_str, status, note)
        self._refresh_attendance()

    def _mark_all_present(self):
        date_str = self.att_date.date().toString("dd-MM-yyyy")
        for s in DB.get_staff():
            DB.mark_attendance(s['id'], date_str, 'Present', '')
        self._refresh_attendance()