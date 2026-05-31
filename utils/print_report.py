# utils/print_report.py

from PyQt5.QtWidgets import QDialog
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtGui import QFont, QTextDocument

FOOTER = [
    "-" * 52,
    "  Developed by Tech Wave Software House",
    "              0321 7165022",
    "=" * 52,
]


def build_records_text(title, records, label_key="date"):
    lines = [
        "=" * 52,
        "              THE VILLAGE",
        "           Restaurant & Cafe",
        "=" * 52,
        f"  {title}",
        "-" * 52,
        f"  {'Period':<18} {'Sales':>10} {'Expenses':>10} {'Profit':>10}",
        "-" * 52,
    ]
    total_rev = total_exp = total_profit = 0
    for rec in records:
        label = str(rec.get(label_key) or rec.get("label", ""))[:18]
        rev = rec["revenue"]
        exp = rec["expenses"]
        profit = rec["profit"]
        total_rev += rev
        total_exp += exp
        total_profit += profit
        lines.append(
            f"  {label:<18} {rev:>10,.0f} {exp:>10,.0f} {profit:>10,.0f}"
        )
    lines += [
        "-" * 52,
        f"  {'TOTAL':<18} {total_rev:>10,.0f} {total_exp:>10,.0f} {total_profit:>10,.0f}",
    ]
    lines.extend(FOOTER)
    return "\n".join(lines)


def build_daily_report_text(date_str, summary, orders):
    lines = [
        "=" * 52,
        "              THE VILLAGE",
        "           Restaurant & Cafe",
        "=" * 52,
        f"  Daily Report — {date_str}",
        "-" * 52,
        f"  Total Sales     : Rs {summary['revenue']:,.0f}",
        f"  Total Expenses  : Rs {summary['expenses']:,.0f}",
        f"  Net Profit/Loss : Rs {summary['profit']:,.0f}",
        f"  Total Orders    : {summary['orders']}",
        f"  Completed       : {summary['completed_orders']}",
        "-" * 52,
        f"  {'Order':<8} {'Customer':<16} {'Total':>10} {'Status':<10}",
        "-" * 52,
    ]
    for o in orders:
        cust = (o.get("customer_name") or "Walk-in")[:16]
        lines.append(
            f"  #{o['id']:<6} {cust:<16} {o['total']:>10,.0f} {o['status']:<10}"
        )
    lines.extend(FOOTER)
    return "\n".join(lines)


def print_text(parent, text, show_dialog=True):
    printer = QPrinter(QPrinter.HighResolution)
    if show_dialog:
        dlg = QPrintDialog(printer, parent)
        if dlg.exec_() != QDialog.Accepted:
            return False
    doc = QTextDocument()
    doc.setPlainText(text)
    doc.setDefaultFont(QFont("Courier New", 10))
    doc.print_(printer)
    return True
