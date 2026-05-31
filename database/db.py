# database/db.py

import sqlite3
import datetime
import os
from utils.paths import get_db_path

DB_PATH = get_db_path()


class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()
        self.seed_data()

    def create_tables(self):
        c = self.conn.cursor()
        c.executescript("""
            CREATE TABLE IF NOT EXISTS menu (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT NOT NULL,
                category TEXT NOT NULL,
                price    REAL NOT NULL,
                stock    INTEGER NOT NULL DEFAULT 0,
                cost     REAL DEFAULT 0,
                description TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS tables_info (
                id     INTEGER PRIMARY KEY,
                name   TEXT NOT NULL,
                seats  INTEGER DEFAULT 4,
                status TEXT DEFAULT 'Available',
                floor  TEXT DEFAULT 'Ground'
            );
            CREATE TABLE IF NOT EXISTS orders (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                table_id   INTEGER,
                customer_id INTEGER DEFAULT NULL,
                total      REAL,
                discount   REAL DEFAULT 0,
                status     TEXT DEFAULT 'Active',
                time       TEXT,
                date       TEXT,
                note       TEXT DEFAULT '',
                waiter     TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS order_items (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER,
                name     TEXT,
                price    REAL,
                qty      INTEGER
            );
            CREATE TABLE IF NOT EXISTS staff (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                name      TEXT NOT NULL,
                role      TEXT NOT NULL,
                phone     TEXT DEFAULT '',
                salary    REAL DEFAULT 0,
                joined    TEXT DEFAULT '',
                address   TEXT DEFAULT '',
                status    TEXT DEFAULT 'Active'
            );
            CREATE TABLE IF NOT EXISTS attendance (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                staff_id INTEGER,
                date     TEXT,
                status   TEXT DEFAULT 'Present',
                note     TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS expenses (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                title    TEXT NOT NULL,
                amount   REAL NOT NULL,
                category TEXT DEFAULT 'General',
                date     TEXT,
                note     TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS customers (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                name         TEXT NOT NULL,
                phone        TEXT DEFAULT '',
                email        TEXT DEFAULT '',
                address      TEXT DEFAULT '',
                total_visits INTEGER DEFAULT 0,
                total_spent  REAL DEFAULT 0,
                joined       TEXT DEFAULT '',
                note         TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS reservations (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                phone         TEXT DEFAULT '',
                table_id      INTEGER,
                date          TEXT,
                time          TEXT,
                people        INTEGER DEFAULT 2,
                status        TEXT DEFAULT 'Confirmed',
                note          TEXT DEFAULT ''
            );
        """)
        self.conn.commit()
        self._migrate()

    def _migrate(self):
        c = self.conn.cursor()
        cols = [r[1] for r in c.execute("PRAGMA table_info(orders)").fetchall()]
        if "customer_name" not in cols:
            c.execute("ALTER TABLE orders ADD COLUMN customer_name TEXT DEFAULT ''")
        self.conn.commit()

    def seed_data(self):
        c = self.conn.cursor()

        # ── Menu ──
        if c.execute("SELECT COUNT(*) FROM menu").fetchone()[0] == 0:
            default_menu = [
                ("Chicken Karahi",   "Main Course", 850,  50, 400, "Juicy karahi with naan"),
                ("Mutton Biryani",   "Rice",        650,  40, 300, "Aromatic mutton biryani"),
                ("Seekh Kabab",      "BBQ",         400,  60, 180, "6 piece seekh kabab"),
                ("Naan",             "Bread",        50, 200,  15, "Tandoor naan"),
                ("Lassi",            "Drinks",      120,  80,  40, "Sweet or salty lassi"),
                ("Zinger Burger",    "Fast Food",   350,  30, 150, "Crispy zinger burger"),
                ("Fish & Chips",     "Main Course", 550,  25, 250, "Fried fish with chips"),
                ("Gulab Jamun",      "Dessert",     150,  45,  50, "2 piece gulab jamun"),
                ("Chicken Sajji",    "BBQ",         950,  20, 450, "Full chicken sajji"),
                ("Daal Makhani",     "Main Course", 450,  35, 180, "Creamy daal makhani"),
                ("Garlic Naan",      "Bread",        80,  90,  25, "Garlic butter naan"),
                ("Mango Shake",      "Drinks",      180,  60,  60, "Fresh mango shake"),
                ("Chicken Pulao",    "Rice",        550,  30, 220, "Afghani chicken pulao"),
                ("Reshmi Kabab",     "BBQ",         500,  40, 200, "Soft reshmi kabab"),
                ("Kheer",            "Dessert",     120,  50,  40, "Traditional kheer"),
                ("Chicken Corn Soup","Soup",        220,  35,  80, "Creamy chicken corn soup"),
                ("Peshwari Naan",    "Bread",       100,  70,  30, "Sweet peshwari naan"),
                ("Cold Coffee",      "Drinks",      200,  55,  70, "Blended cold coffee"),
                ("Fruit Chaat",      "Dessert",     180,  40,  60, "Fresh fruit chaat"),
                ("Beef Nihari",      "Main Course", 750,  25, 350, "Slow cooked beef nihari"),
            ]
            c.executemany(
                "INSERT INTO menu (name,category,price,stock,cost,description) VALUES (?,?,?,?,?,?)",
                default_menu
            )

        # ── Tables ──
        if c.execute("SELECT COUNT(*) FROM tables_info").fetchone()[0] == 0:
            tables = []
            for i in range(1, 9):
                tables.append((i, f"Table {i}", 4, "Available", "Ground Floor"))
            for i in range(9, 17):
                tables.append((i, f"Table {i}", 6, "Available", "First Floor"))
            for i in range(17, 21):
                tables.append((i, f"VIP {i-16}", 8, "Available", "VIP Lounge"))
            c.executemany("INSERT INTO tables_info VALUES (?,?,?,?,?)", tables)

        # ── Staff ──
        if c.execute("SELECT COUNT(*) FROM staff").fetchone()[0] == 0:
            default_staff = [
                ("Ahmed Ali",     "Manager",   "0300-1234567", 45000, "2024-01-01", "Lahore", "Active"),
                ("Bilal Khan",    "Waiter",    "0301-2345678", 25000, "2024-03-01", "Lahore", "Active"),
                ("Kamran Bhai",   "Head Chef", "0302-3456789", 40000, "2024-02-01", "Lahore", "Active"),
                ("Usman Raza",    "Cashier",   "0303-4567890", 28000, "2024-04-01", "Lahore", "Active"),
                ("Tariq Mehmood", "Waiter",    "0304-5678901", 22000, "2024-05-01", "Lahore", "Active"),
                ("Asif Hussain",  "Chef",      "0305-6789012", 32000, "2024-03-15", "Lahore", "Active"),
                ("Zafar Iqbal",   "Guard",     "0306-7890123", 20000, "2024-06-01", "Lahore", "Active"),
                ("Naseem Bano",   "Cleaner",   "0307-8901234", 18000, "2024-07-01", "Lahore", "Active"),
            ]
            c.executemany(
                "INSERT INTO staff (name,role,phone,salary,joined,address,status) VALUES (?,?,?,?,?,?,?)",
                default_staff
            )

        # ── Customers ──
        if c.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            today = datetime.datetime.now().strftime("%d-%m-%Y")
            default_customers = [
                ("Ali Hassan",    "0311-1111111", "ali@gmail.com",    "Gulberg",    5,  8500, today, "VIP customer"),
                ("Sara Khan",     "0322-2222222", "sara@gmail.com",   "DHA",        3,  4200, today, ""),
                ("Raheel Ahmed",  "0333-3333333", "raheel@gmail.com", "Johar Town", 8, 15000, today, "Regular"),
                ("Fatima Malik",  "0344-4444444", "",                 "Model Town", 2,  3100, today, ""),
                ("Hamid Butt",    "0355-5555555", "hamid@gmail.com",  "Cantt",      12, 22000, today, "VIP customer"),
            ]
            c.executemany(
                "INSERT INTO customers (name,phone,email,address,total_visits,total_spent,joined,note) VALUES (?,?,?,?,?,?,?,?)",
                default_customers
            )

        # ── Sample Expenses ──
        if c.execute("SELECT COUNT(*) FROM expenses").fetchone()[0] == 0:
            today = datetime.datetime.now().strftime("%d-%m-%Y")
            default_expenses = [
                ("Vegetables Purchase",  4500, "Ingredients", today, "Daily sabzi"),
                ("Meat Purchase",        12000, "Ingredients", today, "Chicken + mutton"),
                ("Gas Bill",             3500, "Utilities",   today, "Monthly gas"),
                ("Electricity Bill",     8000, "Utilities",   today, "Monthly bijli"),
                ("Staff Meal",           1500, "Staff",       today, "Daily khana"),
                ("Cleaning Supplies",    2000, "Maintenance", today, "Detergent etc"),
            ]
            c.executemany(
                "INSERT INTO expenses (title,amount,category,date,note) VALUES (?,?,?,?,?)",
                default_expenses
            )

        self.conn.commit()

    # ══════════════════════════════════════════════════════════
    #  MENU METHODS
    # ══════════════════════════════════════════════════════════
    def get_menu(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM menu ORDER BY category, name")]

    def get_menu_by_category(self, category):
        if category == "All":
            return self.get_menu()
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM menu WHERE category=? ORDER BY name", (category,))]

    def get_menu_categories(self):
        rows = self.conn.execute(
            "SELECT DISTINCT category FROM menu ORDER BY category").fetchall()
        return [r[0] for r in rows]

    def add_menu_item(self, name, category, price, stock, cost=0, description=""):
        self.conn.execute(
            "INSERT INTO menu (name,category,price,stock,cost,description) VALUES (?,?,?,?,?,?)",
            (name, category, price, stock, cost, description)
        )
        self.conn.commit()

    def update_menu_item(self, mid, name, category, price, stock, cost=0, description=""):
        self.conn.execute(
            "UPDATE menu SET name=?,category=?,price=?,stock=?,cost=?,description=? WHERE id=?",
            (name, category, price, stock, cost, description, mid)
        )
        self.conn.commit()

    def delete_menu_item(self, mid):
        self.conn.execute("DELETE FROM menu WHERE id=?", (mid,))
        self.conn.commit()

    def update_stock(self, mid, stock):
        self.conn.execute("UPDATE menu SET stock=? WHERE id=?", (stock, mid))
        self.conn.commit()

    def reduce_stock_on_order(self, items):
        for item in items:
            self.conn.execute(
                "UPDATE menu SET stock = MAX(0, stock - ?) WHERE id=?",
                (item["qty"], item["id"])
            )
        self.conn.commit()

    def get_top_selling_items(self, limit=10):
        return [dict(r) for r in self.conn.execute("""
            SELECT oi.name, SUM(oi.qty) as total_qty,
                   SUM(oi.qty * oi.price) as total_revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.status = 'Completed'
            GROUP BY oi.name
            ORDER BY total_qty DESC
            LIMIT ?
        """, (limit,))]

    # ══════════════════════════════════════════════════════════
    #  TABLE METHODS
    # ══════════════════════════════════════════════════════════
    def get_tables(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM tables_info ORDER BY id")]

    def get_tables_by_floor(self, floor):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM tables_info WHERE floor=? ORDER BY id", (floor,))]

    def get_table_by_id(self, tid):
        row = self.conn.execute(
            "SELECT * FROM tables_info WHERE id=?", (tid,)).fetchone()
        return dict(row) if row else None

    def set_table_status(self, tid, status):
        self.conn.execute(
            "UPDATE tables_info SET status=? WHERE id=?", (status, tid))
        self.conn.commit()

    def get_available_tables(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM tables_info WHERE status='Available' ORDER BY id")]

    # ══════════════════════════════════════════════════════════
    #  ORDER METHODS
    # ══════════════════════════════════════════════════════════
    def add_order(self, items, note="", discount=0, waiter="", customer_name="", customer_id=None):
        subtotal = sum(i["price"] * i["qty"] for i in items)
        total = max(0, subtotal - discount)
        now = datetime.datetime.now()
        c = self.conn.cursor()
        c.execute(
            """INSERT INTO orders
               (table_id,customer_id,customer_name,total,discount,status,time,date,note,waiter)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (None, customer_id, customer_name, total, discount, "Active",
             now.strftime("%H:%M"), now.strftime("%d-%m-%Y"), note, waiter)
        )
        oid = c.lastrowid
        for item in items:
            c.execute(
                "INSERT INTO order_items (order_id,name,price,qty) VALUES (?,?,?,?)",
                (oid, item["name"], item["price"], item["qty"])
            )
        self.reduce_stock_on_order(items)
        if customer_id:
            self.conn.execute(
                "UPDATE customers SET total_visits=total_visits+1, total_spent=total_spent+? WHERE id=?",
                (total, customer_id)
            )
        self.conn.commit()
        return oid, total

    def complete_order(self, oid):
        row = self.conn.execute(
            "SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if row:
            self.conn.execute(
                "UPDATE orders SET status='Completed' WHERE id=?", (oid,))
            if row["table_id"]:
                self.conn.execute(
                    "UPDATE tables_info SET status='Available' WHERE id=?",
                    (row["table_id"],))
            self.conn.commit()
            return dict(row)
        return None

    def cancel_order(self, oid):
        row = self.conn.execute(
            "SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if row:
            self.conn.execute(
                "UPDATE orders SET status='Cancelled' WHERE id=?", (oid,))
            if row["table_id"]:
                self.conn.execute(
                    "UPDATE tables_info SET status='Available' WHERE id=?",
                    (row["table_id"],))
            self.conn.commit()
            return dict(row)
        return None

    def get_order_by_id(self, oid):
        row = self.conn.execute(
            "SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not row:
            return None
        o = dict(row)
        o["items"] = [dict(r) for r in self.conn.execute(
            "SELECT * FROM order_items WHERE order_id=?", (oid,))]
        return o

    def _restore_stock_by_name(self, items):
        for item in items:
            menu_row = self.conn.execute(
                "SELECT id FROM menu WHERE name=?", (item["name"],)).fetchone()
            if menu_row:
                self.conn.execute(
                    "UPDATE menu SET stock = stock + ? WHERE id=?",
                    (item["qty"], menu_row["id"]))

    def _reduce_stock_by_name(self, items):
        for item in items:
            menu_row = self.conn.execute(
                "SELECT id FROM menu WHERE name=?", (item["name"],)).fetchone()
            if menu_row:
                self.conn.execute(
                    "UPDATE menu SET stock = MAX(0, stock - ?) WHERE id=?",
                    (item["qty"], menu_row["id"]))

    def update_order(self, oid, items, note="", discount=0, waiter="", customer_name=""):
        row = self.conn.execute(
            "SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not row:
            return None

        old_items = [dict(r) for r in self.conn.execute(
            "SELECT * FROM order_items WHERE order_id=?", (oid,))]
        if row["status"] in ("Active", "Completed"):
            self._restore_stock_by_name(old_items)

        subtotal = sum(i["price"] * i["qty"] for i in items)
        total = max(0, subtotal - discount)

        self.conn.execute("DELETE FROM order_items WHERE order_id=?", (oid,))
        for item in items:
            self.conn.execute(
                "INSERT INTO order_items (order_id,name,price,qty) VALUES (?,?,?,?)",
                (oid, item["name"], item["price"], item["qty"])
            )
        self.conn.execute(
            """UPDATE orders SET total=?, discount=?, note=?, waiter=?, customer_name=?
               WHERE id=?""",
            (total, discount, note, waiter, customer_name, oid)
        )
        if row["status"] in ("Active", "Completed"):
            self._reduce_stock_by_name(items)
        self.conn.commit()
        return self.get_order_by_id(oid)

    def delete_order(self, oid):
        row = self.conn.execute(
            "SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not row:
            return False
        items = [dict(r) for r in self.conn.execute(
            "SELECT * FROM order_items WHERE order_id=?", (oid,))]
        if row["status"] in ("Active", "Completed"):
            self._restore_stock_by_name(items)
        if row["table_id"]:
            self.conn.execute(
                "UPDATE tables_info SET status='Available' WHERE id=?",
                (row["table_id"],))
        self.conn.execute("DELETE FROM order_items WHERE order_id=?", (oid,))
        self.conn.execute("DELETE FROM orders WHERE id=?", (oid,))
        self.conn.commit()
        return True

    def get_orders(self, limit=50):
        orders = [dict(r) for r in self.conn.execute(
            "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,))]
        for o in orders:
            o["items"] = [dict(r) for r in self.conn.execute(
                "SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
        return orders

    def get_active_orders(self):
        orders = [dict(r) for r in self.conn.execute(
            "SELECT * FROM orders WHERE status='Active' ORDER BY id DESC")]
        for o in orders:
            o["items"] = [dict(r) for r in self.conn.execute(
                "SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
        return orders

    def get_orders_by_date(self, date_str):
        orders = [dict(r) for r in self.conn.execute(
            "SELECT * FROM orders WHERE date=? ORDER BY id DESC", (date_str,))]
        for o in orders:
            o["items"] = [dict(r) for r in self.conn.execute(
                "SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
        return orders

    def search_orders(self, query):
        q = f"%{query}%"
        orders = [dict(r) for r in self.conn.execute(
            """SELECT * FROM orders
               WHERE CAST(id AS TEXT) LIKE ? OR date LIKE ? OR waiter LIKE ?
               OR customer_name LIKE ?
               ORDER BY id DESC""",
            (q, q, q, q))]
        for o in orders:
            o["items"] = [dict(r) for r in self.conn.execute(
                "SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
        return orders

    # ══════════════════════════════════════════════════════════
    #  REVENUE & ANALYTICS
    # ══════════════════════════════════════════════════════════
    def today_revenue(self):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        row = self.conn.execute(
            "SELECT SUM(total) FROM orders WHERE status='Completed' AND date=?",
            (today,)).fetchone()
        return row[0] or 0

    def monthly_revenue(self):
        month = datetime.datetime.now().strftime("%m-%Y")
        row = self.conn.execute(
            "SELECT SUM(total) FROM orders WHERE status='Completed' AND date LIKE ?",
            (f"%-{month}",)).fetchone()
        return row[0] or 0

    def total_revenue(self):
        row = self.conn.execute(
            "SELECT SUM(total) FROM orders WHERE status='Completed'").fetchone()
        return row[0] or 0

    def today_orders_count(self):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        row = self.conn.execute(
            "SELECT COUNT(*) FROM orders WHERE date=?", (today,)).fetchone()
        return row[0] or 0

    def revenue_by_date(self, days=7):
        results = []
        for i in range(days - 1, -1, -1):
            d = datetime.datetime.now() - datetime.timedelta(days=i)
            date_str = d.strftime("%d-%m-%Y")
            row = self.conn.execute(
                "SELECT SUM(total) FROM orders WHERE status='Completed' AND date=?",
                (date_str,)).fetchone()
            results.append({
                "date": d.strftime("%d %b"),
                "revenue": row[0] or 0
            })
        return results

    def revenue_by_category(self):
        return [dict(r) for r in self.conn.execute("""
            SELECT m.category, SUM(oi.qty * oi.price) as revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            JOIN menu m ON oi.name = m.name
            WHERE o.status = 'Completed'
            GROUP BY m.category
            ORDER BY revenue DESC
        """)]

    def hourly_orders_today(self):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        rows = self.conn.execute(
            "SELECT time, COUNT(*) as cnt FROM orders WHERE date=? GROUP BY time",
            (today,)).fetchall()
        return [dict(r) for r in rows]

    # ══════════════════════════════════════════════════════════
    #  STAFF METHODS
    # ══════════════════════════════════════════════════════════
    def get_staff(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM staff ORDER BY name")]

    def get_active_staff(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM staff WHERE status='Active' ORDER BY name")]

    def add_staff(self, name, role, phone, salary, joined, address=""):
        self.conn.execute(
            "INSERT INTO staff (name,role,phone,salary,joined,address,status) VALUES (?,?,?,?,?,?,?)",
            (name, role, phone, salary, joined, address, "Active")
        )
        self.conn.commit()

    def update_staff(self, sid, name, role, phone, salary, address=""):
        self.conn.execute(
            "UPDATE staff SET name=?,role=?,phone=?,salary=?,address=? WHERE id=?",
            (name, role, phone, salary, address, sid)
        )
        self.conn.commit()

    def delete_staff(self, sid):
        self.conn.execute("DELETE FROM staff WHERE id=?", (sid,))
        self.conn.commit()

    def toggle_staff_status(self, sid):
        row = self.conn.execute(
            "SELECT status FROM staff WHERE id=?", (sid,)).fetchone()
        if row:
            new_status = "Inactive" if row[0] == "Active" else "Active"
            self.conn.execute(
                "UPDATE staff SET status=? WHERE id=?", (new_status, sid))
            self.conn.commit()

    # ── Attendance ──
    def mark_attendance(self, staff_id, date, status, note=""):
        existing = self.conn.execute(
            "SELECT id FROM attendance WHERE staff_id=? AND date=?",
            (staff_id, date)).fetchone()
        if existing:
            self.conn.execute(
                "UPDATE attendance SET status=?,note=? WHERE staff_id=? AND date=?",
                (status, note, staff_id, date)
            )
        else:
            self.conn.execute(
                "INSERT INTO attendance (staff_id,date,status,note) VALUES (?,?,?,?)",
                (staff_id, date, status, note)
            )
        self.conn.commit()

    def get_attendance_by_date(self, date):
        return [dict(r) for r in self.conn.execute("""
            SELECT a.*, s.name, s.role
            FROM attendance a
            JOIN staff s ON a.staff_id = s.id
            WHERE a.date = ?
            ORDER BY s.name
        """, (date,))]

    def get_staff_attendance_summary(self, staff_id):
        rows = self.conn.execute(
            "SELECT status, COUNT(*) as cnt FROM attendance WHERE staff_id=? GROUP BY status",
            (staff_id,)).fetchall()
        return {r["status"]: r["cnt"] for r in rows}

    def get_monthly_salary_expense(self):
        row = self.conn.execute(
            "SELECT SUM(salary) FROM staff WHERE status='Active'").fetchone()
        return row[0] or 0

    # ══════════════════════════════════════════════════════════
    #  EXPENSE METHODS
    # ══════════════════════════════════════════════════════════
    def get_expenses(self, limit=100):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM expenses ORDER BY id DESC LIMIT ?", (limit,))]

    def get_expenses_by_date(self, date_str):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM expenses WHERE date=? ORDER BY id DESC", (date_str,))]

    def add_expense(self, title, amount, category, note=""):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        self.conn.execute(
            "INSERT INTO expenses (title,amount,category,date,note) VALUES (?,?,?,?,?)",
            (title, amount, category, today, note)
        )
        self.conn.commit()

    def delete_expense(self, eid):
        self.conn.execute("DELETE FROM expenses WHERE id=?", (eid,))
        self.conn.commit()

    def today_expenses(self):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        row = self.conn.execute(
            "SELECT SUM(amount) FROM expenses WHERE date=?", (today,)).fetchone()
        return row[0] or 0

    def monthly_expenses(self):
        month = datetime.datetime.now().strftime("%m-%Y")
        row = self.conn.execute(
            "SELECT SUM(amount) FROM expenses WHERE date LIKE ?",
            (f"%-{month}",)).fetchone()
        return row[0] or 0

    def expenses_by_category(self):
        return [dict(r) for r in self.conn.execute("""
            SELECT category, SUM(amount) as total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC
        """)]

    def net_profit_today(self):
        return self.today_revenue() - self.today_expenses()

    def net_profit_monthly(self):
        return self.monthly_revenue() - self.monthly_expenses()

    def get_revenue_by_date(self, date_str):
        row = self.conn.execute(
            "SELECT SUM(total) FROM orders WHERE status='Completed' AND date=?",
            (date_str,)).fetchone()
        return row[0] or 0

    def get_expenses_sum_by_date(self, date_str):
        row = self.conn.execute(
            "SELECT SUM(amount) FROM expenses WHERE date=?",
            (date_str,)).fetchone()
        return row[0] or 0

    def get_orders_count_by_date(self, date_str):
        row = self.conn.execute(
            "SELECT COUNT(*) FROM orders WHERE date=?", (date_str,)).fetchone()
        return row[0] or 0

    def get_completed_orders_count_by_date(self, date_str):
        row = self.conn.execute(
            "SELECT COUNT(*) FROM orders WHERE status='Completed' AND date=?",
            (date_str,)).fetchone()
        return row[0] or 0

    def get_daily_summary(self, date_str):
        revenue = self.get_revenue_by_date(date_str)
        expenses = self.get_expenses_sum_by_date(date_str)
        return {
            "date": date_str,
            "revenue": revenue,
            "expenses": expenses,
            "profit": revenue - expenses,
            "orders": self.get_orders_count_by_date(date_str),
            "completed_orders": self.get_completed_orders_count_by_date(date_str),
        }

    def get_daily_records(self, days=30):
        records = []
        for i in range(days - 1, -1, -1):
            d = datetime.datetime.now() - datetime.timedelta(days=i)
            date_str = d.strftime("%d-%m-%Y")
            records.append(self.get_daily_summary(date_str))
        return records

    def get_weekly_records(self, weeks=8):
        records = []
        for w in range(weeks - 1, -1, -1):
            end = datetime.datetime.now() - datetime.timedelta(weeks=w)
            start = end - datetime.timedelta(days=6)
            revenue = expenses = orders = completed = 0
            for i in range(7):
                d = start + datetime.timedelta(days=i)
                ds = d.strftime("%d-%m-%Y")
                revenue += self.get_revenue_by_date(ds)
                expenses += self.get_expenses_sum_by_date(ds)
                orders += self.get_orders_count_by_date(ds)
                completed += self.get_completed_orders_count_by_date(ds)
            records.append({
                "label": f"{start.strftime('%d %b')} – {end.strftime('%d %b %Y')}",
                "revenue": revenue,
                "expenses": expenses,
                "profit": revenue - expenses,
                "orders": orders,
                "completed_orders": completed,
            })
        return records

    def get_monthly_records(self, months=12):
        records = []
        now = datetime.datetime.now()
        for m in range(months - 1, -1, -1):
            month_date = now.replace(day=1)
            for _ in range(m):
                month_date = (month_date.replace(day=1) - datetime.timedelta(days=1)).replace(day=1)
            month_key = month_date.strftime("%m-%Y")
            row_rev = self.conn.execute(
                "SELECT SUM(total) FROM orders WHERE status='Completed' AND date LIKE ?",
                (f"%-{month_key}",)).fetchone()
            row_exp = self.conn.execute(
                "SELECT SUM(amount) FROM expenses WHERE date LIKE ?",
                (f"%-{month_key}",)).fetchone()
            row_ord = self.conn.execute(
                "SELECT COUNT(*) FROM orders WHERE date LIKE ?",
                (f"%-{month_key}",)).fetchone()
            row_comp = self.conn.execute(
                "SELECT COUNT(*) FROM orders WHERE status='Completed' AND date LIKE ?",
                (f"%-{month_key}",)).fetchone()
            revenue = row_rev[0] or 0
            expenses = row_exp[0] or 0
            records.append({
                "label": month_date.strftime("%B %Y"),
                "revenue": revenue,
                "expenses": expenses,
                "profit": revenue - expenses,
                "orders": row_ord[0] or 0,
                "completed_orders": row_comp[0] or 0,
            })
        return records

    # ══════════════════════════════════════════════════════════
    #  CUSTOMER METHODS
    # ══════════════════════════════════════════════════════════
    def get_customers(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM customers ORDER BY total_spent DESC")]

    def search_customers(self, query):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM customers WHERE name LIKE ? OR phone LIKE ? ORDER BY name",
            (f"%{query}%", f"%{query}%"))]

    def add_customer(self, name, phone, email="", address="", note=""):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        self.conn.execute(
            "INSERT INTO customers (name,phone,email,address,total_visits,total_spent,joined,note) VALUES (?,?,?,?,?,?,?,?)",
            (name, phone, email, address, 0, 0, today, note)
        )
        self.conn.commit()

    def update_customer(self, cid, name, phone, email, address, note):
        self.conn.execute(
            "UPDATE customers SET name=?,phone=?,email=?,address=?,note=? WHERE id=?",
            (name, phone, email, address, note, cid)
        )
        self.conn.commit()

    def delete_customer(self, cid):
        self.conn.execute("DELETE FROM customers WHERE id=?", (cid,))
        self.conn.commit()

    def get_customer_orders(self, customer_id):
        orders = [dict(r) for r in self.conn.execute(
            "SELECT * FROM orders WHERE customer_id=? ORDER BY id DESC",
            (customer_id,))]
        for o in orders:
            o["items"] = [dict(r) for r in self.conn.execute(
                "SELECT * FROM order_items WHERE order_id=?", (o["id"],))]
        return orders

    def get_vip_customers(self, min_spent=10000):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM customers WHERE total_spent >= ? ORDER BY total_spent DESC",
            (min_spent,))]

    # ══════════════════════════════════════════════════════════
    #  RESERVATION METHODS
    # ══════════════════════════════════════════════════════════
    def get_reservations(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM reservations ORDER BY date DESC, time DESC")]

    def get_reservations_by_date(self, date_str):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM reservations WHERE date=? ORDER BY time",
            (date_str,))]

    def get_upcoming_reservations(self):
        today = datetime.datetime.now().strftime("%d-%m-%Y")
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM reservations WHERE date >= ? AND status='Confirmed' ORDER BY date, time",
            (today,))]

    def add_reservation(self, customer_name, phone, table_id, date, time, people, note=""):
        self.conn.execute(
            "INSERT INTO reservations (customer_name,phone,table_id,date,time,people,status,note) VALUES (?,?,?,?,?,?,?,?)",
            (customer_name, phone, table_id, date, time, people, "Confirmed", note)
        )
        self.conn.commit()

    def update_reservation_status(self, rid, status):
        self.conn.execute(
            "UPDATE reservations SET status=? WHERE id=?", (status, rid))
        self.conn.commit()

    def delete_reservation(self, rid):
        self.conn.execute("DELETE FROM reservations WHERE id=?", (rid,))
        self.conn.commit()


# ── Global Instance ──────────────────────────────────────────────
DB = Database()