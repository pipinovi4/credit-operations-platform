from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DejaVuSans", "assets/fonts/DejaVuSans.ttf"))

def build_offer_pdf_bytes(
    version: str = "DEMO-1.0",
    service_name: str = "Credit Operations Platform",
    support_email: str = "support@example.com",
) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
        title=f"Offer {service_name} {version}",
    )

    styles = getSampleStyleSheet()
    base = ParagraphStyle("Base", parent=styles["Normal"], fontName="DejaVuSans", fontSize=11, leading=14)
    h1 = ParagraphStyle("H1", parent=styles["Title"], fontName="DejaVuSans", fontSize=16, leading=20, alignment=1)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="DejaVuSans", fontSize=12, leading=16)

    def bullets(*items: str) -> ListFlowable:
        return ListFlowable([ListItem(Paragraph(i, base)) for i in items], bulletType="bullet")

    story = []
    story.append(Paragraph("DEMO TERMS OF USE", h1))
    story.append(Paragraph("Sample document for a portfolio demonstration", base))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>Document version:</b> {version}", base))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        f"<b>{service_name}</b> is a demonstration project. It is not a real financial service, "
        "does not provide credits or loans, and does not process real applications.",
        base,
    ))
    story.append(Spacer(1, 14))

    story.append(Paragraph("1. Purpose", h2))
    story.append(Paragraph(
        "This document shows how the platform generates a versioned PDF and records its acceptance "
        "during the Telegram application flow.",
        base,
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("2. Demo data", h2))
    story.append(bullets(
        "Use only fictional names, phone numbers, and documents.",
        "Do not upload real personal or financial information.",
        "Demo data may be reset at any time without notice.",
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("3. Acceptance", h2))
    story.append(Paragraph(
        "Pressing “Continue” records the acceptance date and time, document version, "
        "and application identifier, exactly as the production flow would.",
        base,
    ))
    story.append(Spacer(1, 10))

    story.append(Paragraph("4. No warranty", h2))
    story.append(Paragraph("The demo is provided as is, without any guarantees of availability or accuracy.", base))
    story.append(Spacer(1, 14))

    story.append(Paragraph("Contact information", h2))
    story.append(Paragraph(f"Service: {service_name}", base))
    story.append(Paragraph(f"Support email: {support_email}", base))

    doc.build(story)
    return buf.getvalue()