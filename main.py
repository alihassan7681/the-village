import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QStackedWidget, QLabel, QSizePolicy, QPushButton
)
from PyQt5.QtCore import Qt

from config.theme import (
    CARD, BORDER, TEXT, SUBTEXT, ACCENT, ACCENT2, FONT_XL, CARD2,
    apply_to_app, toggle_mode, get_mode, is_dark,
)
from widgets.scroll_page import ScrollPage
from widgets.sidebar import Sidebar
from widgets.app_icons import app_icon, icon_size

from pages.dashboard import DashboardPage
from pages.menu import MenuPage
from pages.orders import OrdersPage
from pages.billing import BillingPage
from pages.inventory import InventoryPage
from pages.daily_report import DailyReportPage
from pages.records import RecordsPage
from pages.analytics import AnalyticsPage
from pages.customers import CustomersPage
from pages.reservations import ReservationsPage
from pages.staff import StaffPage
from pages.expenses import ExpensesPage
from widgets.toast import MobileOrderToast
from utilities.mobile_server import get_signal_bridge


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("The Village — Restaurant POS")
        self.resize(1540, 960)
        self.setMinimumSize(1100, 700)

        central = QWidget()
        central.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self.on_sidebar_change)
        root.addWidget(self.sidebar)

        content = QWidget()
        content.setObjectName("content_area")
        content.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        content.setStyleSheet("#content_area { background: transparent; }")
        content_lay = QVBoxLayout(content)
        content_lay.setContentsMargins(0, 0, 0, 0)
        content_lay.setSpacing(0)

        self.top_bar = QWidget()
        self.top_bar.setMinimumHeight(64)
        self.top_bar.setStyleSheet(f"""
            background: {CARD};
            border-bottom: 1px solid {BORDER};
        """)
        top_lay = QHBoxLayout(self.top_bar)
        top_lay.setContentsMargins(16, 0, 36, 0)

        self.menu_btn = QPushButton()
        self.menu_btn.setIcon(app_icon("menu_toggle", ACCENT))
        self.menu_btn.setIconSize(icon_size())
        self.menu_btn.setFixedSize(48, 48)
        self.menu_btn.setCursor(Qt.PointingHandCursor)
        self.menu_btn.setToolTip("Show / Hide Menu")
        self.menu_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {BORDER};
                border-radius: 10px;
            }}
            QPushButton:hover {{
                background: {CARD2};
                border: 1px solid {ACCENT};
            }}
        """)
        self.menu_btn.clicked.connect(self.toggle_sidebar)
        top_lay.addWidget(self.menu_btn)
        top_lay.addSpacing(12)

        self.page_title = QLabel("Dashboard")
        self.page_title.setStyleSheet(f"""
            font-size: {FONT_XL}px;
            font-weight: bold;
            color: {TEXT};
            background: transparent;
        """)
        top_lay.addWidget(self.page_title)
        top_lay.addStretch()

        # self.theme_btn = QPushButton()
        # self.theme_btn.setFixedHeight(40)
        # self.theme_btn.setCursor(Qt.PointingHandCursor)
        # self.theme_btn.clicked.connect(self.toggle_theme)
        # self._update_theme_btn_label()
        # top_lay.addWidget(self.theme_btn)
        # top_lay.addSpacing(10)

        self.mobile_btn = QPushButton("Mobile Order 📱")
        self.mobile_btn.setFixedHeight(40)
        self.mobile_btn.setCursor(Qt.PointingHandCursor)
        self.mobile_btn.clicked.connect(self.show_mobile_order_dialog)
        self.mobile_btn.setToolTip("Scan QR code to order from mobile")
        top_lay.addWidget(self.mobile_btn)
        top_lay.addSpacing(16)

        dev_lbl = QLabel("Developed by Tech Wave Software House  |  0321 7165022")
        dev_lbl.setStyleSheet(f"""
            font-size: 13px;
            color: {SUBTEXT};
            background: transparent;
        """)
        dev_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        top_lay.addWidget(dev_lbl)

        content_lay.addWidget(self.top_bar)

        self.stack = QStackedWidget()
        self.stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        content_lay.addWidget(self.stack, 1)
        root.addWidget(content, 1)

        self.pages = [
            DashboardPage(main_win=self),
            MenuPage(),
            OrdersPage(main_win=self),
            BillingPage(main_win=self),
            InventoryPage(),
            DailyReportPage(),
            RecordsPage(),
            AnalyticsPage(),
            CustomersPage(),
            ReservationsPage(),
            StaffPage(),
            ExpensesPage(),
        ]

        for i, p in enumerate(self.pages):
            if isinstance(p, OrdersPage):
                self.stack.addWidget(p)
            else:
                scroll = ScrollPage(p)
                scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                self.stack.addWidget(scroll)

        self.stack.setCurrentIndex(0)
        self._apply_chrome_theme()

        # ── Mobile order notification bridge ──────────────────────
        self._order_bridge = get_signal_bridge()
        self._order_bridge.new_order.connect(self._on_mobile_order)

    # def _update_theme_btn_label(self):
    #     if is_dark():
    #         self.theme_btn.setText("Light Mode")
    #         self.theme_btn.setToolTip("Switch to light theme")
    #     else:
    #         self.theme_btn.setText("Dark Mode")
    #         self.theme_btn.setToolTip("Switch to dark theme")

    def _apply_chrome_theme(self):
        from config.theme import BTN_TEXT, is_dark
        self.top_bar.setStyleSheet(f"""
            background: {CARD};
            border-bottom: 1px solid {BORDER};
        """)
        self.page_title.setStyleSheet(f"""
            font-size: {FONT_XL}px;
            font-weight: bold;
            color: {TEXT};
            background: transparent;
        """)
        # self.theme_btn.setStyleSheet(f"""
        #     QPushButton {{
        #         background: {ACCENT};
        #         color: {BTN_TEXT};
        #         border: none;
        #         border-radius: 10px;
        #         padding: 8px 16px;
        #         font-size: 13px;
        #         font-weight: bold;
        #     }}
        #     QPushButton:hover {{ background: {ACCENT}dd; }}
        # """)
        self.mobile_btn.setStyleSheet(f"""
            QPushButton {{
                background: {ACCENT2};
                color: {TEXT if is_dark() else "white"};
                border: none;
                border-radius: 10px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: {ACCENT2}dd; }}
        """)
        self.menu_btn.setIcon(app_icon("menu_toggle", ACCENT))
        self.menu_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {BORDER};
                border-radius: 10px;
            }}
            QPushButton:hover {{
                background: {CARD2};
                border: 1px solid {ACCENT};
            }}
        """)

    # def toggle_theme(self):
    #     toggle_mode()
    #     apply_to_app(QApplication.instance())
    #     self._update_theme_btn_label()
    #     self._apply_chrome_theme()
    #     self.sidebar.apply_theme()
    #     for p in self.pages:
    #         if hasattr(p, "apply_theme"):
    #             p.apply_theme()
    #         elif hasattr(p, "refresh"):
    #             try:
    #                 p.refresh()
    #             except Exception:
    #                 pass

    def show_mobile_order_dialog(self):
        from PyQt5.QtWidgets import QDialog, QDialogButtonBox
        from PyQt5.QtGui import QPixmap
        from PyQt5.QtCore import QTimer
        import threading
        from utilities.mobile_server import get_local_ip, PORT
        import config.theme as theme
        
        url = f"http://{get_local_ip()}:{PORT}"
        
        dlg = QDialog(self)
        dlg.setWindowTitle("Mobile Ordering Portal")
        dlg.setFixedSize(480, 520)
        dlg.setStyleSheet(f"background: {theme.CARD}; color: {theme.TEXT}; border-radius: 16px;")
        
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(24, 24, 24, 24)
        lay.setSpacing(14)
        
        title = QLabel("Mobile Self-Ordering Portal")
        title.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {theme.ACCENT}; background: transparent;")
        title.setAlignment(Qt.AlignCenter)
        lay.addWidget(title)
        
        desc = QLabel(
            "Connect your mobile phone to the same Wi-Fi network as this laptop, "
            "then scan this QR code or type the link below to place orders instantly!"
        )
        desc.setWordWrap(True)
        desc.setStyleSheet(f"font-size: 13px; color: {theme.SUBTEXT}; background: transparent; line-height: 1.4;")
        desc.setAlignment(Qt.AlignCenter)
        lay.addWidget(desc)
        
        # QR Code loading
        qr_lbl = QLabel()
        qr_lbl.setFixedSize(220, 220)
        qr_lbl.setAlignment(Qt.AlignCenter)
        qr_lbl.setStyleSheet(f"background: white; border: 1.5px solid {theme.BORDER}; border-radius: 12px; padding: 10px;")
        
        # Fetch QR from web or fallback to offline text
        def load_qr():
            try:
                import urllib.request
                api_url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={url}"
                data = urllib.request.urlopen(api_url, timeout=3).read()
                pix = QPixmap()
                pix.loadFromData(data)
                qr_lbl.setPixmap(pix)
            except Exception:
                qr_lbl.setText("<b>QR Code Offline</b><br><br>Scan is offline.<br>Please open the link manually.")
                qr_lbl.setStyleSheet(f"background: {theme.CARD2}; border: 1px dashed {theme.BORDER}; color: {theme.SUBTEXT}; border-radius: 12px; font-size: 12px; text-align: center; padding: 20px;")
        
        # Run QR loading in a thread to avoid freezing GUI
        threading.Thread(target=load_qr, daemon=True).start()
        
        qr_row = QHBoxLayout()
        qr_row.addStretch()
        qr_row.addWidget(qr_lbl)
        qr_row.addStretch()
        lay.addLayout(qr_row)
        
        link_box = QWidget()
        link_box.setStyleSheet(f"background: {theme.CARD2}; border: 1px solid {theme.BORDER}; border-radius: 8px;")
        lb_lay = QHBoxLayout(link_box)
        lb_lay.setContentsMargins(12, 10, 12, 10)
        
        link_lbl = QLabel(url)
        link_lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {theme.ACCENT}; background: transparent;")
        lb_lay.addWidget(link_lbl, 1)
        
        copy_btn = QPushButton("Copy")
        copy_btn.setCursor(Qt.PointingHandCursor)
        copy_btn.setFixedSize(70, 32)
        copy_btn.setStyleSheet(f"""
            QPushButton {{
                background: {theme.ACCENT};
                color: {theme.BTN_TEXT};
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: {theme.ACCENT}dd; }}
        """)
        def copy_link():
            QApplication.clipboard().setText(url)
            copy_btn.setText("Copied!")
            QTimer.singleShot(1500, lambda: copy_btn.setText("Copy"))
            
        copy_btn.clicked.connect(copy_link)
        lb_lay.addWidget(copy_btn)
        lay.addWidget(link_box)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(dlg.reject)
        buttons.setStyleSheet(f"background: transparent;")
        
        # Override buttons layout styles
        for btn in buttons.findChildren(QPushButton):
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {theme.CARD2};
                    color: {theme.TEXT};
                    border: 1px solid {theme.BORDER};
                    border-radius: 8px;
                    padding: 8px 16px;
                    font-weight: bold;
                }}
                QPushButton:hover {{ background: {theme.CARD2}dd; }}
            """)
            
        lay.addWidget(buttons)
        dlg.exec_()

    def toggle_sidebar(self):
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def _active_page(self):
        widget = self.stack.currentWidget()
        if isinstance(widget, ScrollPage):
            return widget.widget()
        return widget

    def on_sidebar_change(self, idx: int):
        if 0 <= idx < self.stack.count():
            self.stack.setCurrentIndex(idx)
            if idx < len(Sidebar.PAGE_TITLES):
                self.page_title.setText(Sidebar.PAGE_TITLES[idx])
            page = self._active_page()
            if page and hasattr(page, "refresh"):
                try:
                    page.refresh()
                except Exception:
                    pass
            try:
                self.sidebar.refresh_stats()
            except Exception:
                pass

    def refresh_all(self):
        for p in self.pages:
            if hasattr(p, "refresh"):
                try:
                    p.refresh()
                except Exception:
                    pass
        try:
            self.sidebar.refresh_stats()
        except Exception:
            pass

    # ── Mobile order notification handler ────────────────────────
    def _on_mobile_order(self, info: dict):
        """Called (on the main thread) when the mobile server receives a new order."""
        toast = MobileOrderToast(info, self._navigate_to_orders, parent=self)
        toast.show()

    def _navigate_to_orders(self, _info=None):
        """Switch to the Orders page and refresh it."""
        orders_idx = 2          # Orders is the 3rd page (index 2)
        self.stack.setCurrentIndex(orders_idx)
        self.sidebar.set_active(orders_idx)
        self.page_title.setText("Orders")
        page = self._active_page()
        if page and hasattr(page, "refresh"):
            try:
                page.refresh()
            except Exception:
                pass


def main():
    app = QApplication(sys.argv)
    from config.theme import apply_to_app, set_mode
    from PyQt5.QtCore import QTimer
    from widgets.splash import TechWaveSplashScreen

    set_mode("light")
    apply_to_app(app)
    
    # ── Display Tech Wave Splash Screen ────────────────────────
    splash = TechWaveSplashScreen()
    splash.show()
    app.processEvents()

    # Start Mobile Self-Ordering Server in background
    from utilities.mobile_server import start_server
    start_server()
    
    win = MainWindow()
    
    def transition_to_main():
        splash.close()
        win.show()
        splash.deleteLater()

    # Show splash for exactly 2.5 seconds, then transition to main window
    QTimer.singleShot(2500, transition_to_main)
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
