# utils/receipt.py

import os
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QTextEdit
from PyQt5.QtPrintSupport import QPrinter, QPrintDialog
from PyQt5.QtGui import QFont, QTextDocument
from config.theme import CARD, CARD2, TEXT
from config.theme import make_btn


def build_receipt_html(order):
    disc = order.get("discount", 0) or 0
    subtotal = sum(i["price"] * i["qty"] for i in order["items"])
    customer = order.get("customer_name") or "Walk-in Guest"
    note_html = f"""
    <div style='margin: 8px 0; padding: 8px; background-color: #f8fafc; border-left: 3px solid #b91c1c; border-radius: 6px; font-size: 11px;'>
        <b>Note:</b> {order['note']}
    </div>
    """ if order.get("note") else ""
    
    from utils.paths import get_resource_path
    logo_path = "file:///" + get_resource_path(os.path.join("assets", "logo.png")).replace("\\", "/")
    qr_path = "file:///" + get_resource_path(os.path.join("assets", "payment_qr.jpg")).replace("\\", "/")

    items_rows = ""
    for item in order["items"]:
        total_price = item['price'] * item['qty']
        items_rows += f"""
        <tr style='border-bottom: 1.5px dotted #cbd5e1;'>
            <td style='padding: 8px 10px; font-weight: bold; color: #1e293b;'>{item['name']}</td>
            <td style='text-align: center; padding: 8px 0; color: #475569; font-weight: 500;'>{item['qty']}</td>
            <td style='text-align: right; padding: 8px 0; font-family: monospace; color: #475569;'>Rs {item['price']:,.0f}</td>
            <td style='text-align: right; padding: 8px 10px; font-family: monospace; font-weight: bold; color: #0f172a;'>Rs {total_price:,.0f}</td>
        </tr>
        """

    disc_row = ""
    if disc:
        disc_row = f"""
        <tr>
            <td colspan='2' style='padding: 4px 10px; color: #b91c1c; font-weight: bold;'>DISCOUNT</td>
            <td style='text-align: right; padding: 4px 10px; color: #b91c1c; font-family: monospace; font-weight: bold;'>- Rs {disc:,.0f}</td>
        </tr>
        """

    html = f"""
    <html>
    <head>
        <style>
            body {{
                font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif;
                font-size: 11.5px;
                color: #0f172a;
                margin: 0;
                padding: 0;
                background-color: #ffffff;
            }}
            .receipt-container {{
                width: 340px;
                box-sizing: border-box;
                margin: 0 auto;
                padding: 6px;
                background: #ffffff;
            }}
            .center {{
                text-align: center;
            }}
            .brand-header {{
                margin-bottom: 12px;
            }}
            .header-title {{
                font-size: 26px;
                font-weight: 900;
                color: #b91c1c;
                letter-spacing: 3px;
                margin: 0;
            }}
            .header-subtitle {{
                font-size: 11px;
                font-weight: 700;
                color: #475569;
                letter-spacing: 1.5px;
                margin-top: 2px;
            }}
            .header-address {{
                font-size: 10.5px;
                color: #475569;
                line-height: 1.4;
                margin-top: 4px;
            }}
            .divider {{
                text-align: center;
                margin: 12px 0;
            }}
            .items-table {{
                width: 100%%;
                border-collapse: collapse;
                margin: 10px 0;
            }}
            .items-table th {{
                background-color: #f1f5f9;
                border-top: 1.5px solid #cbd5e1;
                border-bottom: 1.5px solid #cbd5e1;
                padding: 8px 10px;
                font-size: 10px;
                font-weight: bold;
                color: #475569;
            }}
            .brand-footer {{
                font-size: 10px;
                font-weight: 600;
                color: #94a3b8;
                letter-spacing: 0.5px;
                line-height: 1.4;
            }}
        </style>
    </head>
    <body>
        <div class='receipt-container'>
            <!-- Brand Header -->
            <div class='center brand-header'>
                <img src='{logo_path}' width='85' style='display: block; margin: 0 auto;' />
                <div style='font-size: 10px; font-weight: bold; letter-spacing: 2px; color: #475569; margin: 8px 0 2px 0;'>— T H E —</div>
                <div class='header-title'>VILLAGE</div>
                <div class='header-subtitle'>RESTAURANT</div>
                <div style='color: #b91c1c; font-size: 10px; margin: 2px 0 6px 0;'>⚜ ⚜ ⚜</div>
                <div class='header-address'>Chak No. 139 G.B Rajana, Faisalabad Bypass,<br>Near Warehouse Fatima Fertilizer</div>
                <div class='header-address' style='font-weight: bold; margin-top: 4px; color: #1e293b; font-size: 11px;'><span style='color: #b91c1c;'>📞</span> 0306-5844666 | 0301-5844666</div>
            </div>
            
            <!-- Ornamental Divider -->
            <div class='divider'>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
                <span style='display: inline-block; color: #b91c1c; font-size: 14px; margin: 0 8px; vertical-align: middle;'>❦</span>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
            </div>
            
            <!-- Meta Details Card (No Table No) -->
            <table style='width: 100%%; background-color: #f8fafc; border: 1.5px solid #e2e8f0; border-radius: 12px; padding: 12px; font-size: 11px;'>
                <tr>
                    <td style='vertical-align: top; width: 50%%; padding-right: 8px;'>
                        <table style='width: 100%%;'>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>🧾 RECEIPT #:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>TV-2026-00{order['id']}</td>
                            </tr>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>🆔 ORDER ID:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>#{order['id']}</td>
                            </tr>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>👤 CUSTOMER:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>{customer}</td>
                            </tr>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>🛍️ TYPE:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>Dine In</td>
                            </tr>
                        </table>
                    </td>
                    <td style='border-left: 1.5px dashed #cbd5e1; padding-left: 8px; vertical-align: top; width: 50%%;'>
                        <table style='width: 100%%;'>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>📅 DATE:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>{order['date']}</td>
                            </tr>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>🕒 TIME:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>{order['time']}</td>
                            </tr>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>🤵 WAITER:</td>
                                <td style='padding: 4px 0; text-align: right; font-weight: bold; color: #0f172a;'>{order.get('waiter') or 'N/A'}</td>
                            </tr>
                            <tr>
                                <td style='padding: 4px 0; color: #64748b; font-weight: bold;'>✔️ STATUS:</td>
                                <td style='padding: 4px 0; text-align: right;'><span style='background-color: #b91c1c; color: white; padding: 2px 8px; border-radius: 20px; font-weight: bold; font-size: 9px; text-transform: uppercase;'>{order['status']}</span></td>
                            </tr>
                        </table>
                    </td>
                </tr>
            </table>
            
            {note_html}
            
            <!-- Ornamental Divider -->
            <div class='divider'>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
                <span style='display: inline-block; color: #b91c1c; font-size: 14px; margin: 0 8px; vertical-align: middle;'>❦</span>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
            </div>
            
            <!-- Items Table -->
            <table class='items-table'>
                <thead>
                    <tr>
                        <th style='text-align: left;'>ITEM DESCRIPTION</th>
                        <th style='text-align: center; width: 45px;'>QTY</th>
                        <th style='text-align: right; width: 75px;'>RATE</th>
                        <th style='text-align: right; width: 85px;'>AMOUNT</th>
                    </tr>
                </thead>
                <tbody>
                    {items_rows}
                </tbody>
            </table>
            
            <!-- Totals Area -->
            <table style='width: 100%%; border-collapse: collapse; margin-top: 10px;'>
                <tr>
                    <td colspan='2' style='text-align: left; padding: 4px 10px; color: #475569; font-weight: bold;'>SUBTOTAL</td>
                    <td style='text-align: right; padding: 4px 10px; font-family: monospace; font-weight: bold; color: #0f172a;'>Rs {subtotal:,.0f}</td>
                </tr>
                {disc_row}
            </table>
            
            <!-- Premium Grand Total Box -->
            <div style='margin-top: 10px; background-color: #fef2f2; border: 1.5px solid #fecaca; border-radius: 12px; padding: 12px; text-align: center;'>
                <table style='width: 100%%;'>
                    <tr>
                        <td style='text-align: left; font-size: 14px; font-weight: 800; color: #b91c1c;'>NET TOTAL</td>
                        <td style='text-align: right; font-size: 16px; font-weight: 900; color: #b91c1c; font-family: monospace;'>Rs {order['total']:,.0f}</td>
                    </tr>
                </table>
            </div>
            
            <!-- Ornamental Divider -->
            <div class='divider'>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
                <span style='display: inline-block; color: #b91c1c; font-size: 14px; margin: 0 8px; vertical-align: middle;'>❦</span>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
            </div>
            
            <!-- Greetings & Pay QR Row -->
            <table style='width: 100%%; margin-top: 15px;'>
                <tr>
                    <!-- Left Column: Thank You -->
                    <td style='width: 50%%; vertical-align: middle; text-align: center; padding-right: 8px;'>
                        <div style='font-size: 17px; font-family: Georgia, serif; font-weight: bold; font-style: italic; color: #b91c1c;'>Thank You</div>
                        <div style='font-size: 10px; font-weight: bold; letter-spacing: 1px; color: #1e293b; margin: 4px 0;'>— FOR VISITING! —</div>
                        <div style='font-size: 10px; color: #64748b; line-height: 1.3;'>Please share your valuable feedback with us</div>
                        <div style='color: #b91c1c; font-size: 14px; margin-top: 6px;'>★ ★ ★ ★ ★</div>
                    </td>
                    <!-- Right Column: SCAN TO PAY QR -->
                    <td style='border-left: 1.5px dashed #cbd5e1; padding-left: 8px; text-align: center; width: 50%%; vertical-align: top;'>
                        <div style='display: inline-block; background: white; padding: 6px; border: 1.5px solid #cbd5e1; border-radius: 10px;'>
                            <div style='background-color: #b91c1c; color: white; font-size: 8px; font-weight: bold; padding: 2px 8px; border-radius: 4px; letter-spacing: 0.5px; margin-bottom: 4px;'>SCAN TO PAY</div>
                            <img src='{qr_path}' width='100' style='display: block; margin: 0 auto;' />
                        </div>
                        <div style='font-size: 8.5px; font-weight: bold; color: #64748b; margin-top: 4px;'>easypaisa | JazzCash | BANK</div>
                        <div style='font-size: 8.5px; color: #b91c1c; font-weight: bold; margin-top: 2px;'>• DIGITAL PAYMENT ACCEPTED •</div>
                    </td>
                </tr>
            </table>
            
            <!-- Ornamental Divider -->
            <div class='divider'>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
                <span style='display: inline-block; color: #b91c1c; font-size: 14px; margin: 0 8px; vertical-align: middle;'>❦</span>
                <span style='display: inline-block; width: 38%%; border-top: 1.5px dashed #cbd5e1; vertical-align: middle;'></span>
            </div>
            
            <!-- Footer Signature -->
            <div class='center brand-footer'>
                Developed & Maintained By<br>
                <b style='color: #b91c1c; font-size: 11px;'>TECH WAVE SOFTWARE HOUSE</b><br>
                <span style='color: #475569; font-weight: bold;'>📞 0321 7165022</span>
            </div>
        </div>
    </body>
    </html>
    """
    return html


def print_receipt(parent, order, show_dialog=False):
    html = build_receipt_html(order)
    printer = QPrinter(QPrinter.HighResolution)
    if show_dialog:
        dlg = QPrintDialog(printer, parent)
        if dlg.exec_() != QDialog.Accepted:
            return False
    doc = QTextDocument()
    doc.setHtml(html)
    doc.print_(printer)
    return True


def show_receipt_dialog(parent, order, auto_print=False):
    html = build_receipt_html(order)
    oid = order["id"]

    if auto_print:
        try:
            print_receipt(parent, order, show_dialog=False)
        except Exception:
            pass

    dlg = QDialog(parent)
    dlg.setWindowTitle(f"Receipt — Order #{oid}")
    dlg.setFixedSize(500, 780)
    dlg.setStyleSheet(f"background: {CARD}; color: {TEXT};")
    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(20, 20, 20, 20)
    lay.setSpacing(10)

    text_edit = QTextEdit()
    text_edit.setReadOnly(True)
    text_edit.setHtml(html)
    text_edit.setStyleSheet(
        f"background: white; color: black; font-family: 'Segoe UI', Arial; "
        f"font-size: 13px; border-radius: 12px; padding: 16px; border: 1px solid #e2e8f0;"
    )
    lay.addWidget(text_edit)

    btn_row = QHBoxLayout()
    print_btn = make_btn("Print Receipt", "#b91c1c", TEXT)
    print_btn.clicked.connect(lambda: print_receipt(dlg, order, show_dialog=True))
    close = make_btn("Close Preview", CARD2, TEXT)
    close.clicked.connect(dlg.close)
    btn_row.addWidget(print_btn)
    btn_row.addStretch()
    btn_row.addWidget(close)
    lay.addLayout(btn_row)
    dlg.exec_()
