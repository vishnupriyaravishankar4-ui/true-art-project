from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime


def generate_report(
        filename,
        bmr_file,
        artwork_file,
        results,
        matches,
        mismatches,
        not_found,
        status):

    doc = SimpleDocTemplate(filename)

    styles = getSampleStyleSheet()

    elements = []

    # =========================
    # TRUE ART HEADER
    # =========================

    title = Paragraph(
        "TRUE ART Validation Report",
        styles['Title']
    )

    subtitle = Paragraph(
        "Artwork Validation & Approval System",
        styles['Heading3']
    )

    elements.append(title)
    elements.append(subtitle)
    elements.append(Spacer(1, 20))

    # =========================
    # REPORT DETAILS
    # =========================

    report_id = datetime.now().strftime(
        "VAL-%Y%m%d-%H%M%S"
    )

    generated_time = datetime.now().strftime(
        "%d-%b-%Y %I:%M %p"
    )

    elements.append(
        Paragraph(
            f"<b>Report ID:</b> {report_id}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"<b>Generated On:</b> {generated_time}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 15))

    # =========================
    # DOCUMENT INFORMATION
    # =========================

    elements.append(
        Paragraph(
            "<b>Document Information</b>",
            styles['Heading2']
        )
    )

    elements.append(
        Paragraph(
            f"BMR File: {bmr_file}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Artwork File: {artwork_file}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 15))

    # =========================
    # VALIDATION SUMMARY
    # =========================

    total_fields = matches + mismatches

    accuracy = 0

    if total_fields > 0:
        accuracy = round(
            (matches / total_fields) * 100,
            2
        )

    elements.append(
        Paragraph(
            "<b>Validation Summary</b>",
            styles['Heading2']
        )
    )

    elements.append(
        Paragraph(
            f"Status: <b>{status}</b>",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Total Fields Compared: {total_fields}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Matched Fields: {matches}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Mismatched Fields: {mismatches}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Not Found Fields: {not_found}",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            f"Validation Accuracy: {accuracy}%",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 20))

    # =========================
    # RESULT MESSAGE
    # =========================

    if status == "APPROVED":

        elements.append(
            Paragraph(
                "✅ VALIDATION APPROVED",
                styles['Heading2']
            )
        )

        elements.append(
            Paragraph(
                "All compared fields matched successfully.",
                styles['Normal']
            )
        )

    else:

        elements.append(
            Paragraph(
                "⚠ REVIEW REQUIRED",
                styles['Heading2']
            )
        )

        elements.append(
            Paragraph(
                "One or more discrepancies were detected.",
                styles['Normal']
            )
        )

    elements.append(Spacer(1, 20))

    # =========================
    # COMPARISON TABLE
    # =========================

    table_data = [[
        "Field",
        "BMR Value",
        "Artwork Value",
        "Status"
    ]]

    for row in results:

        table_data.append([
            row["field"],
            row["bmr"],
            row["artwork"],
            row["status"]
        ])

    table = Table(table_data)

    table.setStyle(
        TableStyle([

            ('BACKGROUND',
             (0, 0),
             (-1, 0),
             colors.HexColor('#2563EB')),

            ('TEXTCOLOR',
             (0, 0),
             (-1, 0),
             colors.white),

            ('GRID',
             (0, 0),
             (-1, -1),
             1,
             colors.black),

            ('ALIGN',
             (0, 0),
             (-1, -1),
             'CENTER'),

            ('FONTNAME',
             (0, 0),
             (-1, 0),
             'Helvetica-Bold'),

            ('BACKGROUND',
             (0, 1),
             (-1, -1),
             colors.whitesmoke)
        ])
    )

    elements.append(table)

    elements.append(Spacer(1, 20))

    # =========================
    # OCR DETAILS
    # =========================

    elements.append(
        Paragraph(
            "<b>Validation Engine Information</b>",
            styles['Heading2']
        )
    )

    elements.append(
        Paragraph(
            "OCR Engine Used: Tesseract OCR",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            "Extraction Method: OCR + Text Parsing",
            styles['Normal']
        )
    )

    elements.append(
        Paragraph(
            "Validation Method: Field-by-Field Comparison",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 15))

    # =========================
    # FOOTER
    # =========================

    elements.append(
        Paragraph(
            "Generated by TRUE ART - Artwork Validation & Approval System",
            styles['Italic']
        )
    )

    doc.build(elements)