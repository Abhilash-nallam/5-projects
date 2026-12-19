from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from models import Order
from utils import format_local_datetime


def create_invoice(order: Order, customer_name: str) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        title=f"Invoice {order.order_number}",
    )
    styles = getSampleStyleSheet()
    content = [
        Paragraph("<b>FASHION AT YOUR DOORSTEP</b>", styles["Title"]),
        Paragraph("DEMO INVOICE · No real payment was processed", styles["Normal"]),
        Spacer(1, 10 * mm),
        Paragraph(f"<b>Order:</b> {escape(order.order_number)}", styles["Normal"]),
        Paragraph(f"<b>Placed:</b> {format_local_datetime(order.order_date)}", styles["Normal"]),
        Paragraph(f"<b>Customer:</b> {escape(customer_name)}", styles["Normal"]),
        Paragraph(
            f"<b>Delivery address:</b> {escape(order.house_number)}, {escape(order.street)}, "
            f"{escape(order.city)} - {escape(order.pin_code)}",
            styles["Normal"],
        ),
        Spacer(1, 8 * mm),
    ]
    rows = [["Product", "Size", "Qty", "Unit price", "Amount"]]
    for item in order.items:
        rows.append(
            [
                f"{item.product_name} · {item.brand}",
                item.size,
                str(item.quantity),
                f"Rs. {item.unit_price:,}",
                f"Rs. {item.unit_price * item.quantity:,}",
            ]
        )
    payment_label = (
        "Payable on delivery (demo)"
        if order.payment and order.payment.status == "Pending collection"
        else "Total paid (demo)"
    )
    rows.extend(
        [
            ["", "", "", "Subtotal", f"Rs. {order.subtotal:,}"],
            ["", "", "", "Discount", f"- Rs. {order.discount:,}"],
            ["", "", "", "Delivery", f"Rs. {order.delivery_fee:,}"],
            ["", "", "", payment_label, f"Rs. {order.total:,}"],
        ]
    )
    table = Table(rows, colWidths=[72 * mm, 20 * mm, 15 * mm, 30 * mm, 33 * mm], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#171717")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#dedbd5")),
                ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#faf9f6")),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    content.extend([table, Spacer(1, 8 * mm), Paragraph("Thank you for shopping with us.", styles["Normal"])])
    document.build(content)
    return buffer.getvalue()
