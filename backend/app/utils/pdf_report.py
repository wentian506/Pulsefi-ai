"""
Generates the downloadable lender-ready PDF report (Business Summary,
Financial Identity, Momentum Score, Loan Readiness, Recommendations,
Fraud Report) using ReportLab.
"""
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

PRIMARY = colors.HexColor("#0B6E4F")
SECONDARY = colors.HexColor("#1ABC9C")
DANGER = colors.HexColor("#F0435A")


def build_report_pdf(business: dict, identity: dict, momentum: dict,
                      loan: dict, fraud_alerts: list, coach_items: list) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=22 * mm, bottomMargin=18 * mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=styles["Title"], textColor=PRIMARY, fontSize=20)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], textColor=PRIMARY, spaceBefore=14)
    body = styles["BodyText"]

    story = [
        Paragraph("PulseFi AI — Living Financial Identity Report", title_style),
        Paragraph(f"{business.get('name','')} &nbsp;|&nbsp; GSTIN: {business.get('gstin','—')}", body),
        Spacer(1, 10),

        Paragraph("Financial Identity", h2),
        Table(
            [["Dimension", "Score", "Status"]] + [
                [identity[k]["label"], f"{identity[k]['value']}", identity[k]["status"]]
                for k in ["stability", "growth", "cashflow", "digital", "compliance", "liquidity", "fraud_risk", "loan_readiness"]
            ],
            colWidths=[220, 80, 100],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ]),
        ),

        Paragraph("Momentum Score", h2),
        Paragraph(f"Current: {momentum['current_score']} · Trend: {momentum['trend'].capitalize()} · "
                   f"Projected next month: {momentum['projected_next']}", body),

        Paragraph("Loan Readiness", h2),
        Paragraph(f"Probability: {loan['probability']}%", body),
        Table(
            [["Driver", "Contribution"]] + [[d["label"], f"{d['weight']}%"] for d in loan["drivers"]],
            colWidths=[280, 100],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), SECONDARY),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
            ]),
        ),

        Paragraph("AI Coach Recommendations", h2),
        *[Paragraph(f"• <b>{c['title']}</b> — {c['why']} ({c['impact_label']})", body) for c in coach_items],

        Paragraph("Fraud Report", h2),
        *(
            [Paragraph(f"• <b>{a['title']}</b> [{a['severity'].upper()}] — {a['reason']} → {a['recommended_action']}", body)
             for a in fraud_alerts]
            or [Paragraph("No open fraud alerts.", body)]
        ),
    ]

    doc.build(story)
    return buf.getvalue()
