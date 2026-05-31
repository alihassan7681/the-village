# pages/orders.py

import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QScrollArea, QGridLayout, QComboBox, QLineEdit,
    QDoubleSpinBox, QTextEdit, QDialog, QDialogButtonBox,
    QMessageBox, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor
import config.theme as theme
from config.theme import GREEN, RED, YELLOW, FONT_XL
from config.theme import make_icon_btn
from database.db import DB
from utils.receipt import show_receipt_dialog
from pages.order_edit import EditOrderDialog


class StockAlertBanner(QFrame):
    """Repeating low-stock warning on the Orders page."""

    LOW_THRESHOLD = 10

    def __init__(self, parent=None):
        super().__init__(parent)
        self._flash_on = False
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 10)
        self.icon_lbl = QLabel("!")
        self.icon_lbl.setFixedWidth(22)
        self.msg = QLabel()
        self.msg.setWordWrap(True)
        lay.addWidget(self.icon_lbl)
        lay.addWidget(self.msg, 1)
        self.hide()

    def refresh(self, flash=False):
        low = [m for m in DB.get_menu() if m["stock"] < self.LOW_THRESHOLD]
        if not low:
            self.hide()
            return

        if flash:
            self._flash_on = not self._flash_on
        else:
            self._flash_on = True

        names = ", ".join(f"{m['name']} ({m['stock']} left)" for m in low[:6])
        if len(low) > 6:
            names += f"  +{len(low) - 6} more items"

        self.msg.setText(f"LOW STOCK — Please restock: {names}")
        bg = theme.RED if self._flash_on else theme.YELLOW
        fg = theme.ALERT_TEXT if self._flash_on else theme.TEXT
        self.icon_lbl.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {fg}; background: transparent;"
        )
        self.msg.setStyleSheet(
            f"font-size: 13px; font-weight: bold; color: {fg}; background: transparent;"
        )
        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border-radius: 10px;
                border: 2px solid {theme.RED};
            }}
        """)
        self.show()


class MenuItemCard(QFrame):
    def __init__(self, item, on_add, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFixedSize(190, 135)
        self.setCursor(Qt.PointingHandCursor)
        self._apply_card_style()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(3)

        self.name_lbl = QLabel(item["name"])
        self.name_lbl.setWordWrap(True)

        self.cat_lbl = QLabel(item["category"])

        self.price_lbl = QLabel(f"Rs {item['price']:,.0f}")

        self.stock_lbl = QLabel(f"Stock: {item['stock']}")

        lay.addWidget(self.name_lbl)
        lay.addWidget(self.cat_lbl)
        lay.addWidget(self.price_lbl)
        lay.addWidget(self.stock_lbl)
        self._apply_labels()
        self.mousePressEvent = lambda e: on_add(item)

    def _apply_card_style(self):
        low = self.item["stock"] < StockAlertBanner.LOW_THRESHOLD
        border = theme.RED if low else theme.BORDER
        bg = theme.CARD2 if low else theme.CARD
        self.setStyleSheet(f"""
            QFrame {{
                background: {bg};
                border-radius: 12px;
                border: 2px solid {border};
            }}
            QFrame:hover {{
                border: 2px solid {theme.ACCENT};
                background: {theme.CARD2};
            }}
        """)

    def _apply_labels(self):
        self.name_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {theme.TEXT}; background: transparent; border: none;"
        )
        self.cat_lbl.setStyleSheet(
            f"font-size: 10px; color: {theme.SUBTEXT}; background: transparent; border: none;"
        )
        self.price_lbl.setStyleSheet(
            f"font-size: 15px; font-weight: bold; color: {theme.ACCENT}; background: transparent; border: none;"
        )
        stock_color = RED if self.item["stock"] < 10 else YELLOW if self.item["stock"] < 20 else GREEN
        self.stock_lbl.setStyleSheet(
            f"font-size: 10px; color: {stock_color}; background: transparent; border: none;"
        )


class PlacedOrderCard(QFrame):
    def __init__(self, order, on_edit, on_receipt, on_delete, parent=None):
        super().__init__(parent)
        self.order = order
        self.setStyleSheet(f"""
            QFrame {{
                background: {theme.CARD2};
                border-radius: 10px;
                border: 1px solid {theme.BORDER};
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(6)

        top = QHBoxLayout()
        oid_lbl = QLabel(f"Order #{order['id']}")
        oid_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {theme.ACCENT}; background: transparent; border: none;"
        )
        status = order["status"]
        st_color = GREEN if status == "Completed" else RED if status == "Cancelled" else YELLOW
        st_lbl = QLabel(status)
        st_lbl.setStyleSheet(
            f"font-size: 11px; font-weight: bold; color: {st_color}; background: transparent; border: none;"
        )
        top.addWidget(oid_lbl)
        top.addStretch()
        top.addWidget(st_lbl)
        lay.addLayout(top)

        cust = order.get("customer_name") or "Walk-in"
        items_txt = ", ".join(f"{i['name']} x{i['qty']}" for i in order["items"][:3])
        if len(order["items"]) > 3:
            items_txt += f" +{len(order['items']) - 3} more"
        info = QLabel(f"{cust}\n{items_txt}")
        info.setWordWrap(True)
        info.setStyleSheet(
            f"font-size: 12px; color: {theme.SUBTEXT}; background: transparent; border: none;"
        )
        lay.addWidget(info)

        total = QLabel(f"Total: Rs {order['total']:,.0f}")
        total.setStyleSheet(
            f"font-size: 14px; font-weight: bold; color: {GREEN}; background: transparent; border: none;"
        )
        lay.addWidget(total)

        btns = QHBoxLayout()
        btns.setSpacing(6)
        oid = order["id"]
        edit_btn = make_icon_btn(" Edit", YELLOW, theme.BTN_TEXT, "edit", "#1a1a1a", pad="6px 12px", font_size=12)
        edit_btn.clicked.connect(lambda: on_edit(oid))
        rcpt_btn = make_icon_btn(" Receipt", theme.ACCENT2, theme.BTN_TEXT, "receipt", pad="6px 12px", font_size=12)
        rcpt_btn.clicked.connect(lambda: on_receipt(oid))
        del_btn = make_icon_btn(" Delete", RED, theme.BTN_TEXT, "delete", pad="6px 12px", font_size=12)
        del_btn.clicked.connect(lambda: on_delete(oid))
        btns.addWidget(edit_btn)
        btns.addWidget(rcpt_btn)
        btns.addWidget(del_btn)
        btns.addStretch()
        lay.addLayout(btns)


class CustomerNameDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Customer Name")
        self.setFixedSize(380, 180)
        self.setStyleSheet(f"background: {theme.CARD}; color: {theme.TEXT};")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(12)

        lbl = QLabel("Whose order is this?")
        lbl.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {theme.TEXT};")
        lay.addWidget(lbl)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter customer name...")
        self.name_edit.setFixedHeight(40)
        lay.addWidget(self.name_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

        self.name_edit.returnPressed.connect(self.accept)

    def get_name(self):
        return self.name_edit.text().strip()


class OrdersPage(QWidget):
    def __init__(self, main_win=None, parent=None):
        super().__init__(parent)
        self.main_win = main_win
        self.cart = []
        self.setStyleSheet(f".{self.__class__.__name__} {{ background: transparent; }}")
        self._build()
        self._alert_timer = QTimer(self)
        self._alert_timer.timeout.connect(self._tick_stock_alert)
        self._alert_timer.start(12000)

    def _tick_stock_alert(self):
        if self.isVisible():
            self.stock_alert.refresh(flash=True)

    def apply_theme(self):
        self.title_lbl.setStyleSheet(
            f"font-size: {FONT_XL}px; font-weight: bold; color: {theme.TEXT};"
        )
        self.stock_alert.refresh()
        self.reload_ui()

    def _build(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(30, 25, 30, 25)
        root.setSpacing(20)

        # LEFT — Menu
        left = QVBoxLayout()
        left.setSpacing(12)

        title = QLabel("New Order")
        title.setStyleSheet(f"font-size: {FONT_XL}px; font-weight: bold; color: {theme.TEXT};")
        self.title_lbl = title
        left.addWidget(title)

        self.stock_alert = StockAlertBanner()
        left.addWidget(self.stock_alert)

        top_row = QHBoxLayout()
        wl = QLabel("Waiter:")
        wl.setStyleSheet(f"color: {theme.SUBTEXT};")
        self.waiter_cb = QComboBox()
        self.waiter_cb.setFixedWidth(180)
        self.waiter_cb.setFixedHeight(36)
        top_row.addWidget(wl)
        top_row.addWidget(self.waiter_cb)
        top_row.addStretch()
        left.addLayout(top_row)

        filter_row = QHBoxLayout()
        self.menu_search = QLineEdit()
        self.menu_search.setPlaceholderText("Search menu...")
        self.menu_search.setFixedHeight(36)
        self.menu_search.textChanged.connect(self.load_menu)

        self.cat_cb = QComboBox()
        self.cat_cb.setFixedHeight(36)
        self.cat_cb.setFixedWidth(160)
        self.cat_cb.currentTextChanged.connect(self.load_menu)

        filter_row.addWidget(self.menu_search)
        filter_row.addWidget(self.cat_cb)
        left.addLayout(filter_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        self.menu_container = QWidget()
        self.menu_container.setStyleSheet("background: transparent;")
        self.menu_grid = QGridLayout(self.menu_container)
        self.menu_grid.setSpacing(12)
        self.menu_grid.setContentsMargins(0, 4, 0, 4)
        scroll.setWidget(self.menu_container)
        left.addWidget(scroll, 1)

        root.addLayout(left, 3)

        # RIGHT — Cart (top, expands) + Placed Orders (bottom, compact)
        right = QVBoxLayout()
        right.setSpacing(8)

        cart_lbl = QLabel("New Cart")
        cart_lbl.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {theme.TEXT};")
        right.addWidget(cart_lbl)

        self.cart_tbl = QTableWidget()
        self.cart_tbl.setColumnCount(4)
        self.cart_tbl.setHorizontalHeaderLabels(["Item", "Qty", "Price", ""])
        self.cart_tbl.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.cart_tbl.setEditTriggers(QTableWidget.NoEditTriggers)
        self.cart_tbl.verticalHeader().setVisible(False)
        self.cart_tbl.setMinimumHeight(200)
        self.cart_tbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right.addWidget(self.cart_tbl, 1)

        disc_row = QHBoxLayout()
        dl = QLabel("Discount (Rs):")
        dl.setStyleSheet(f"color: {theme.SUBTEXT}; font-size: 12px;")
        self.discount_spin = QDoubleSpinBox()
        self.discount_spin.setRange(0, 99999)
        self.discount_spin.setPrefix("Rs ")
        self.discount_spin.setFixedHeight(34)
        self.discount_spin.valueChanged.connect(self._update_total)
        disc_row.addWidget(dl)
        disc_row.addWidget(self.discount_spin)
        right.addLayout(disc_row)

        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Order note...")
        self.note_edit.setFixedHeight(50)
        right.addWidget(self.note_edit)

        self.total_lbl = QLabel("Total: Rs 0")
        self.total_lbl.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {GREEN};")
        right.addWidget(self.total_lbl)

        btn_row = QHBoxLayout()
        place_btn = make_icon_btn(" Place Order", GREEN, theme.BTN_TEXT, "check", pad="10px 16px", font_size=15)
        place_btn.setFixedHeight(48)
        place_btn.clicked.connect(self.place_order)
        clear_btn = make_icon_btn(" Clear", RED, theme.BTN_TEXT, "clear", pad="10px 16px", font_size=14)
        clear_btn.setFixedHeight(48)
        clear_btn.clicked.connect(self.clear_cart)
        btn_row.addWidget(place_btn)
        btn_row.addWidget(clear_btn)
        right.addLayout(btn_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background: {theme.BORDER}; border: none;")
        sep.setFixedHeight(1)
        right.addWidget(sep)

        placed_lbl = QLabel("Placed Orders (Last 2)")
        placed_lbl.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {theme.SUBTEXT};")
        right.addWidget(placed_lbl)

        self.placed_scroll = QScrollArea()
        self.placed_scroll.setWidgetResizable(True)
        self.placed_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.placed_scroll.setStyleSheet("background: transparent; border: none;")
        self.placed_scroll.setFixedHeight(270)
        self.placed_scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.placed_container = QWidget()
        self.placed_container.setStyleSheet("background: transparent;")
        self.placed_layout = QVBoxLayout(self.placed_container)
        self.placed_layout.setSpacing(8)
        self.placed_layout.setContentsMargins(0, 0, 4, 0)
        self.placed_scroll.setWidget(self.placed_container)
        right.addWidget(self.placed_scroll)

        root.addLayout(right, 2)

        self.reload_ui()

    def refresh(self):
        self.reload_ui()
        self._refresh_placed_orders()

    def reload_ui(self):
        self.waiter_cb.clear()
        self.waiter_cb.addItem("-- Select Waiter --")
        for s in DB.get_active_staff():
            if s["role"] in ("Waiter", "Manager", "Cashier"):
                self.waiter_cb.addItem(s["name"])

        cats = ["All"] + DB.get_menu_categories()
        self.cat_cb.clear()
        self.cat_cb.addItems(cats)

        self.load_menu()
        self._refresh_placed_orders()
        if hasattr(self, "stock_alert"):
            self.stock_alert.refresh()

    def _refresh_placed_orders(self):
        while self.placed_layout.count():
            item = self.placed_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        today = datetime.datetime.now().strftime("%d-%m-%Y")
        orders = DB.get_orders_by_date(today)
        orders = sorted(orders, key=lambda o: o["id"], reverse=True)[:2]

        if not orders:
            empty = QLabel("No orders placed yet today.")
            empty.setStyleSheet(f"color: {theme.SUBTEXT}; font-size: 13px; padding: 8px;")
            self.placed_layout.addWidget(empty)
            return

        for order in orders:
            card = PlacedOrderCard(
                order,
                self._edit_placed_order,
                self._receipt_placed_order,
                self._delete_placed_order,
            )
            self.placed_layout.addWidget(card)

    def _edit_placed_order(self, oid):
        order = DB.get_order_by_id(oid)
        if not order:
            return
        dlg = EditOrderDialog(order, self)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.saved_data
            DB.update_order(
                oid, data["items"], data["note"],
                data["discount"], data["waiter"], data["customer_name"],
            )
            self._refresh_placed_orders()
            if self.main_win:
                self.main_win.refresh_all()

    def _receipt_placed_order(self, oid):
        order = DB.get_order_by_id(oid)
        if order:
            show_receipt_dialog(self, order, auto_print=False)

    def _delete_placed_order(self, oid):
        reply = QMessageBox.question(
            self, "Delete Order",
            f"Delete order #{oid}?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes and DB.delete_order(oid):
            self._refresh_placed_orders()
            if self.main_win:
                self.main_win.refresh_all()

    def load_menu(self):
        while self.menu_grid.count():
            w = self.menu_grid.takeAt(0).widget()
            if w:
                w.deleteLater()

        cat    = self.cat_cb.currentText()
        search = self.menu_search.text().lower()
        menu   = DB.get_menu()

        if cat != "All":
            menu = [m for m in menu if m["category"] == cat]
        if search:
            menu = [m for m in menu if search in m["name"].lower()]

        for i, m in enumerate(menu):
            card = MenuItemCard(m, self.add_to_cart)
            self.menu_grid.addWidget(card, i // 3, i % 3)

    def add_to_cart(self, m):
        if m["stock"] <= 0:
            QMessageBox.warning(self, "Out of Stock", f"'{m['name']}' is out of stock!")
            return
        for item in self.cart:
            if item["id"] == m["id"]:
                item["qty"] += 1
                self._update_cart_ui()
                return
        self.cart.append({
            "id": m["id"], "name": m["name"],
            "price": m["price"], "qty": 1,
        })
        self._update_cart_ui()

    def remove_from_cart(self, mid):
        self.cart = [i for i in self.cart if i["id"] != mid]
        self._update_cart_ui()

    def _update_cart_ui(self):
        self.cart_tbl.setRowCount(len(self.cart))
        subtotal = sum(i["price"] * i["qty"] for i in self.cart)
        for r, item in enumerate(self.cart):
            self.cart_tbl.setItem(r, 0, QTableWidgetItem(item["name"]))
            self.cart_tbl.setItem(r, 1, QTableWidgetItem(str(item["qty"])))
            self.cart_tbl.setItem(r, 2, QTableWidgetItem(f"Rs {item['price']*item['qty']:,.0f}"))
            rm = make_icon_btn("", RED, theme.BTN_TEXT, "remove", pad="4px 8px", font_size=11)
            rm.setFixedWidth(36)
            iid = item["id"]
            rm.clicked.connect(lambda _, i=iid: self.remove_from_cart(i))
            self.cart_tbl.setCellWidget(r, 3, rm)
            self.cart_tbl.setRowHeight(r, 36)
        self._update_total(subtotal=subtotal)

    def _update_total(self, subtotal=None):
        if subtotal is None:
            subtotal = sum(i["price"] * i["qty"] for i in self.cart)
        discount = self.discount_spin.value()
        total = max(0, subtotal - discount)
        self.total_lbl.setText(f"Total: Rs {total:,.0f}")

    def clear_cart(self):
        self.cart = []
        self.discount_spin.setValue(0)
        self.note_edit.clear()
        self._update_cart_ui()

    def place_order(self):
        if not self.cart:
            QMessageBox.warning(self, "Empty Cart", "Your cart is empty!")
            return

        dlg = CustomerNameDialog(self)
        if dlg.exec_() != QDialog.Accepted:
            return

        customer_name = dlg.get_name()
        if not customer_name:
            QMessageBox.warning(self, "Customer Name", "Customer name is required!")
            return

        waiter = self.waiter_cb.currentText() if self.waiter_cb.currentIndex() > 0 else ""
        note = self.note_edit.toPlainText().strip()
        discount = self.discount_spin.value()

        oid, total = DB.add_order(self.cart, note, discount, waiter, customer_name)

        order = DB.get_order_by_id(oid)
        if order:
            show_receipt_dialog(self, order, auto_print=True)

        self.clear_cart()
        self._refresh_placed_orders()
        self.stock_alert.refresh()
        self.reload_ui()
        if self.main_win:
            self.main_win.refresh_all()
