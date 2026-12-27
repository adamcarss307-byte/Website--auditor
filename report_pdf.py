from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from datetime import datetime
import os


def generate_pdf(audit_data, ai_report, output_file):
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)

    doc = SimpleDocTemplate(
        output_file,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        fontSize=24,
        leading=28,
        alignment=TA_CENTER,
        spaceAfter=12
    )

    subtitle_style = ParagraphStyle(
        "SubtitleCustom",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "HeadingCustom",
        parent=styles["Heading2"],
        fontSize=15,
        leading=19,
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        "NormalCustom",
        parent=styles["Normal"],
        fontSize=10,
        leading=15,
        spaceAfter=6
    )

    small_style = ParagraphStyle(
        "SmallCustom",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.grey
    )

    story = []

    url = audit_data.get("final_url", "")
    score = audit_data.get("score", 0)

    story.append(Paragraph("WEBSITE AUDIT REPORT", title_style))
    story.append(Paragraph(
        "Professional SEO & Technical Website Analysis",
        subtitle_style
    ))

    info_data = [
        ["Target URL", url],
        ["Technical Score", f"{score}/100"],
        ["HTTP Status", str(audit_data.get("status_code", ""))],
        ["HTTPS", "Yes" if audit_data.get("https") else "No"],
    ]

    info_table = Table(info_data, colWidths=[45 * mm, 125 * mm])

    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F2F4F7")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#333333")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9DDE3")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    story.append(info_table)
    story.append(Spacer(1, 12))

    score_text = "Excellent" if score >= 90 else (
        "Good" if score >= 75 else (
            "Needs Improvement" if score >= 50 else "Critical"
        )
    )

    story.append(Paragraph("Technical Score", heading_style))

    score_table = Table(
        [[f"{score}/100", score_text]],
        colWidths=[50 * mm, 120 * mm]
    )

    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#EAF2FF")),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#F7F7F7")),
        ("FONTNAME", (0, 0), (0, 0), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 16),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#D9DDE3")),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))

    story.append(score_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Technical Findings", heading_style))

    findings = [
        ["Metric", "Result"],
        ["Page Title", "Present" if audit_data.get("title") else "Missing"],
        ["Meta Description", "Present" if audit_data.get("meta_description") else "Missing"],
        ["H1 Headings", str(audit_data.get("h1_count", 0))],
        ["H2 Headings", str(audit_data.get("h2_count", 0))],
        ["Images", str(audit_data.get("image_count", 0))],
        ["Images Missing ALT", str(audit_data.get("images_missing_alt", 0))],
        ["Canonical", "Present" if audit_data.get("canonical") else "Missing"],
        ["Links Found", str(audit_data.get("links_found", 0))],
        ["Page Size", f"{audit_data.get('page_size_bytes', 0):,} bytes"],
    ]

    findings_table = Table(
        findings,
        colWidths=[90 * mm, 80 * mm]
    )

    findings_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D9DDE3")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(findings_table)
    story.append(Spacer(1, 15))

    story.append(Paragraph("AI Analysis", heading_style))

    clean_report = ai_report.replace("\n", "<br/>")

    story.append(
        Paragraph(clean_report, normal_style)
    )

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "This report is based only on the technical data collected during the audit. "
        "Additional tests may be required for performance, mobile usability, "
        "structured data and other advanced SEO factors.",
        small_style
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        small_style
    ))

    doc.build(story)

    return output_file
