from pathlib import Path
from xml.sax.saxutils import escape

import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from config import APP_NAME

from services.billing_service import get_bill


# ==========================================
# INVOICE COLORS
# ==========================================

PRIMARY_COLOR = colors.HexColor("#2563EB")
DARK_COLOR = colors.HexColor("#0F172A")
LIGHT_COLOR = colors.HexColor("#F1F5F9")
BORDER_COLOR = colors.HexColor("#CBD5E1")

SUCCESS_COLOR = colors.HexColor("#15803D")
WARNING_COLOR = colors.HexColor("#B45309")
ERROR_COLOR = colors.HexColor("#B91C1C")


# ==========================================
# FORMAT CURRENCY
# ==========================================

def format_currency(amount):

    return f"INR {float(amount or 0):,.2f}"


# ==========================================
# SAFE TEXT
# ==========================================

def safe_text(value):

    if value is None or str(value).strip() == "":
        return "N/A"

    return escape(str(value)).replace(
        "\n",
        "<br/>"
    )


# ==========================================
# PAYMENT STATUS COLOR
# ==========================================

def get_status_color(status):

    status_colors = {

        "Paid": SUCCESS_COLOR,

        "Partial": WARNING_COLOR,

        "Pending": ERROR_COLOR

    }

    return status_colors.get(
        status,
        DARK_COLOR
    )


# ==========================================
# DEFAULT INVOICE FILENAME
# ==========================================

def get_invoice_filename(bill_id):

    return f"BILL-{int(bill_id):04d}_Invoice.pdf"


# ==========================================
# GENERATE PDF INVOICE
# ==========================================

def generate_invoice_pdf(bill_id, output_path):

    bill = get_bill(bill_id)

    if not bill:

        raise ValueError(
            "Bill record not found."
        )

    output_path = Path(output_path).resolve()

    if output_path.suffix.lower() != ".pdf":

        output_path = output_path.with_suffix(
            ".pdf"
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    document = SimpleDocTemplate(

        str(output_path),

        pagesize=A4,

        rightMargin=18 * mm,

        leftMargin=18 * mm,

        topMargin=15 * mm,

        bottomMargin=18 * mm,

        title=f"Invoice BILL-{bill_id:04d}",

        author=APP_NAME

    )

    styles = getSampleStyleSheet()

    styles.add(

        ParagraphStyle(

            name="HospitalHeading",

            fontName="Helvetica-Bold",

            fontSize=21,

            leading=26,

            alignment=TA_CENTER,

            textColor=PRIMARY_COLOR,

            spaceAfter=8

        )

    )

    styles.add(

        ParagraphStyle(

            name="InvoiceHeading",

            fontName="Helvetica-Bold",

            fontSize=15,

            leading=20,

            alignment=TA_CENTER,

            textColor=DARK_COLOR,

            spaceAfter=12

        )

    )

    styles.add(

        ParagraphStyle(

            name="InvoiceBody",

            fontName="Helvetica",

            fontSize=10,

            leading=15,

            textColor=DARK_COLOR

        )

    )

    styles.add(

        ParagraphStyle(

            name="SectionHeading",

            fontName="Helvetica-Bold",

            fontSize=12,

            leading=16,

            textColor=PRIMARY_COLOR,

            spaceBefore=10,

            spaceAfter=8

        )

    )

    styles.add(

        ParagraphStyle(

            name="InvoiceFooter",

            fontName="Helvetica",

            fontSize=9,

            leading=13,

            alignment=TA_CENTER,

            textColor=colors.HexColor("#64748B")

        )

    )

    elements = []

    # ======================================
    # HOSPITAL HEADER
    # ======================================

    elements.append(

        Paragraph(

            safe_text(APP_NAME.upper()),

            styles["HospitalHeading"]

        )

    )

    elements.append(

        Paragraph(

            "HOSPITAL BILL INVOICE",

            styles["InvoiceHeading"]

        )

    )

    elements.append(Spacer(1, 8))

    # ======================================
    # INVOICE INFORMATION
    # ======================================

    invoice_information = [

        [

            "Invoice Number",

            f"BILL-{bill_id:04d}",

            "Bill Date",

            bill["bill_date"]

        ],

        [

            "Billing Type",

            bill["billing_type"],

            "Payment Status",

            bill["payment_status"]

        ]

    ]

    information_table = Table(

        invoice_information,

        colWidths=[
            34 * mm,
            53 * mm,
            34 * mm,
            53 * mm
        ]

    )

    information_table.setStyle(

        TableStyle([

            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_COLOR),

            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),

            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),

            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),

            ("TEXTCOLOR", (0, 0), (-1, -1), DARK_COLOR),

            ("FONTSIZE", (0, 0), (-1, -1), 9),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("TOPPADDING", (0, 0), (-1, -1), 9),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR)

        ])

    )

    elements.append(information_table)

    elements.append(Spacer(1, 12))

    # ======================================
    # PATIENT INFORMATION
    # ======================================

    elements.append(

        Paragraph(

            "Patient Information",

            styles["SectionHeading"]

        )

    )

    patient_information = [

        [

            "Patient ID",

            f"PAT-{bill['patient_id']:04d}"

        ],

        [

            "Patient Name",

            Paragraph(
                safe_text(bill["patient_name"]),
                styles["InvoiceBody"]
            )

        ],

        [

            "Phone Number",

            Paragraph(
                safe_text(bill["phone"]),
                styles["InvoiceBody"]
            )

        ],

        [

            "Doctor",

            Paragraph(
                safe_text(bill["doctor_name"]),
                styles["InvoiceBody"]
            )

        ],

        [

            "Admission ID",

            (
                f"ADM-{bill['admission_id']:04d}"
                if bill["admission_id"]
                else "Not Applicable"
            )

        ],

        [

            "Description",

            Paragraph(
                safe_text(bill["description"]),
                styles["InvoiceBody"]
            )

        ]

    ]

    patient_table = Table(

        patient_information,

        colWidths=[
            45 * mm,
            129 * mm
        ]

    )

    patient_table.setStyle(

        TableStyle([

            ("BACKGROUND", (0, 0), (0, -1), LIGHT_COLOR),

            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),

            ("FONTNAME", (1, 0), (1, -1), "Helvetica"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("TEXTCOLOR", (0, 0), (-1, -1), DARK_COLOR),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),

            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR)

        ])

    )

    elements.append(patient_table)

    elements.append(Spacer(1, 12))

    # ======================================
    # BILLING CHARGE DETAILS
    # ======================================

    elements.append(

        Paragraph(

            "Itemized Billing Details",

            styles["SectionHeading"]

        )

    )

    bed_description = (

        f"Bed Charges ({bill['bed_days']} days x "
        f"{format_currency(bill['bed_daily_charge'])})"

    )

    charge_details = [

        ["S.No.", "Description", "Amount"],

        [
            "1",
            "Doctor Consultation",
            format_currency(bill["consultation_charge"])
        ],

        [
            "2",
            bed_description,
            format_currency(bill["bed_charge"])
        ],

        [
            "3",
            "Medicine Charges",
            format_currency(bill["medicine_charge"])
        ],

        [
            "4",
            "Treatment Charges",
            format_currency(bill["treatment_charge"])
        ],

        [
            "5",
            "Other Charges",
            format_currency(bill["other_charge"])
        ]

    ]

    charge_table = Table(

        charge_details,

        colWidths=[
            15 * mm,
            104 * mm,
            55 * mm
        ],

        repeatRows=1

    )

    charge_table.setStyle(

        TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0), PRIMARY_COLOR),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("ALIGN", (0, 0), (0, -1), "CENTER"),

            ("ALIGN", (2, 1), (2, -1), "RIGHT"),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("TOPPADDING", (0, 0), (-1, -1), 9),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                LIGHT_COLOR
            ]),

            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR)

        ])

    )

    elements.append(charge_table)

    elements.append(Spacer(1, 12))

    # ======================================
    # PAYMENT SUMMARY
    # ======================================

    elements.append(

        Paragraph(

            "Payment Summary",

            styles["SectionHeading"]

        )

    )

    summary_data = [

        [
            "Subtotal",
            format_currency(bill["subtotal"])
        ],

        [
            "Discount",
            format_currency(bill["discount_amount"])
        ],

        [
            "FINAL BILL AMOUNT",
            format_currency(bill["total_amount"])
        ],

        [
            "Paid Amount",
            format_currency(bill["paid_amount"])
        ],

        [
            "Outstanding Balance",
            format_currency(bill["balance_amount"])
        ],

        [
            "Payment Status",
            bill["payment_status"]
        ],

        [
            "Latest Payment Method",
            bill["payment_method"] or "Not Paid"
        ]

    ]

    summary_table = Table(

        summary_data,

        colWidths=[
            119 * mm,
            55 * mm
        ]

    )

    status_color = get_status_color(

        bill["payment_status"]

    )

    summary_table.setStyle(

        TableStyle([

            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("ALIGN", (1, 0), (1, -1), "RIGHT"),

            ("BACKGROUND", (0, 2), (-1, 2), PRIMARY_COLOR),

            ("TEXTCOLOR", (0, 2), (-1, 2), colors.white),

            ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"),

            ("BACKGROUND", (0, 4), (-1, 4), LIGHT_COLOR),

            ("FONTNAME", (0, 4), (-1, 4), "Helvetica-Bold"),

            ("TEXTCOLOR", (1, 5), (1, 5), status_color),

            ("FONTNAME", (1, 5), (1, 5), "Helvetica-Bold"),

            ("TOPPADDING", (0, 0), (-1, -1), 8),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),

            ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR)

        ])

    )

    elements.append(summary_table)

    # ======================================
    # ADDITIONAL NOTES
    # ======================================

    if bill["notes"]:

        elements.append(Spacer(1, 12))

        elements.append(

            Paragraph(

                "Additional Notes",

                styles["SectionHeading"]

            )

        )

        elements.append(

            Paragraph(

                safe_text(bill["notes"]),

                styles["InvoiceBody"]

            )

        )

    # ======================================
    # INVOICE FOOTER
    # ======================================

    elements.append(Spacer(1, 20))

    elements.append(

        Paragraph(

            "Thank you for choosing our hospital.",

            styles["InvoiceFooter"]

        )

    )

    elements.append(Spacer(1, 5))

    elements.append(

        Paragraph(

            "This is a computer-generated invoice.",

            styles["InvoiceFooter"]

        )

    )

    # ======================================
    # BUILD PDF
    # ======================================

    document.build(elements)

    return str(output_path)


# ==========================================
# OPEN GENERATED PDF
# ==========================================

def open_invoice_pdf(file_path):

    path = Path(file_path).resolve()

    if not path.exists():

        raise FileNotFoundError(
            "Invoice file does not exist."
        )

    if os.name != "nt":

        raise OSError(
            "Automatic PDF opening is supported on Windows."
        )

    os.startfile(str(path))

    return True