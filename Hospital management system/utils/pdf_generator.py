from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime

# Set font path and register
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(BASE_DIR, "fonts", "DejaVuSans.ttf")
pdfmetrics.registerFont(TTFont("DejaVuSans", FONT_PATH))

def generate_receipt(appointment, user, tax_percent=10):
    quantity = 1
    unit_price = appointment.amount  # ✅ dynamic
    subtotal = unit_price * quantity
    tax_amount = subtotal * (tax_percent / 100)
    total = subtotal + tax_amount

    # Create receipt folder
    receipt_dir = "generated_receipts"
    os.makedirs(receipt_dir, exist_ok=True)
    receipt_path = os.path.join(receipt_dir, f"receipt_{appointment.id}.pdf")

    # Setup document
    doc = SimpleDocTemplate(
        receipt_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    styles = getSampleStyleSheet()
    content = []

    # ---------- Header ----------
    logo_path = "static/logo22.png"
    logo = Image(logo_path, width=1.2 * inch, height=1.0 * inch) if os.path.exists(logo_path) else Paragraph("City Care Hospital", styles["Title"])

    address_para = Paragraph(
        "<para align='right'><b>City Care Hospital</b><br/>123 Health Road<br/>Hyderabad, India<br/>+91-9876543210<br/>care@hospital.com</para>",
        styles["Normal"]
    )

    header_table = Table([[logo, address_para]], colWidths=[100, 400])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT")
    ]))
    content.append(header_table)
    content.append(Spacer(1, 10))

    # ---------- Title ----------
    title = Paragraph('<font name="DejaVuSans" size=16 color="blue"><b>DOCTOR VISIT RECEIPT</b></font>', styles["Title"])
    content.append(title)
    content.append(Spacer(1, 20))

    # ---------- Customer Info ----------
    top_data = [
        ["CUSTOMER", "", Paragraph("<b>Receipt Number:</b>", styles["Normal"]), f"RCP{appointment.id:04d}"],
        [user.username, "", Paragraph("<b>Receipt Date:</b>", styles["Normal"]), datetime.now().strftime("%d-%m-%Y %I:%M %p")],
        ["Andhra Pradesh, India", "", Paragraph("<b>Payment Method:</b>", styles["Normal"]), "Online (Razorpay)"],
    ]
    top_table = Table(top_data, colWidths=[170, 30, 110, 190])
    top_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'DejaVuSans'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
    ]))
    content.append(top_table)
    content.append(Spacer(1, 20))

    # ---------- Billing Table ----------
    table_data = [
        ['DESCRIPTION', 'DURATION', 'UNIT PRICE', 'SUBTOTAL', 'TAX'],
        ['Doctor Visit Services', '1 Hour', f'₹{unit_price:.2f}', f'₹{subtotal:.2f}', f'₹{tax_amount:.2f}']
    ]
    table = Table(table_data, colWidths=[200, 80, 80, 80, 80])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#3F51B5")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (1,1), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('FONTNAME', (0,0), (-1,-1), 'DejaVuSans'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
    ]))
    content.append(table)
    content.append(Spacer(1, 30))

    # ---------- Totals ----------
    totals_data = [
        ["", "Subtotal:", f"₹{subtotal:.2f}"],
        ["", f"Tax ({tax_percent}%)", f"₹{tax_amount:.2f}"],
        ["", "Total:", f"₹{total:.2f}"]
    ]
    totals_table = Table(totals_data, colWidths=[300, 100, 100])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (1,0), (-1,-1), 'RIGHT'),
        ('FONTSIZE', (0,0), (-1,-1), 10),
        ('FONTNAME', (0,0), (-1,-1), 'DejaVuSans'),
        ('TEXTCOLOR', (1,2), (-1,2), colors.black),
        ('LINEABOVE', (1,2), (-1,2), 0.75, colors.black),
    ]))
    content.append(totals_table)
    content.append(Spacer(1, 30))

    # ---------- Footer ----------
    centered_style = ParagraphStyle(
        name="CenteredStyle",
        parent=styles["Normal"],
        fontName="DejaVuSans",
        alignment=1,
        fontSize=10,
        italic=True
    )
    content.append(Paragraph("Thank you for your payment and visit!", centered_style))

    # ---------- Build PDF ----------
    doc.build(content)
    return receipt_path
