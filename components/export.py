import io
import os
import json
from datetime import datetime
from pathlib import Path

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, PageBreak
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_OK = True
except ImportError:
    DOCX_OK = False


PURPLE = colors.HexColor("#7C3AED")
BLUE = colors.HexColor("#2563EB")
CYAN = colors.HexColor("#0891B2")
DARK_BG = colors.HexColor("#1E1B4B")
LIGHT_TEXT = colors.HexColor("#F8FAFC")
SECTION_COLORS = {
    "Definition":     colors.HexColor("#7C3AED"),
    "Advantages":     colors.HexColor("#059669"),
    "Disadvantages":  colors.HexColor("#DC2626"),
    "Importance":     colors.HexColor("#D97706"),
    "Examples":       colors.HexColor("#2563EB"),
    "Applications":   colors.HexColor("#0891B2"),
    "Future Scope":   colors.HexColor("#9333EA"),
    "Detailed Notes": colors.HexColor("#7C3AED"),
    "Related Concepts": colors.HexColor("#BE185D"),
}


def export_notes_pdf(topic: str, content: dict, quiz: dict | None = None) -> bytes:
    if not REPORTLAB_OK:
        raise ImportError("reportlab not installed.")

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=1.5*cm, rightMargin=1.5*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "MFTitle", parent=styles["Title"],
        fontSize=26, textColor=colors.white,
        backColor=PURPLE, alignment=TA_CENTER,
        spaceAfter=6, spaceBefore=6,
        leftIndent=-10, rightIndent=-10,
        borderPad=12,
    )
    subtitle_style = ParagraphStyle(
        "MFSubtitle", parent=styles["Normal"],
        fontSize=11, textColor=colors.HexColor("#A78BFA"),
        alignment=TA_CENTER, spaceAfter=16,
    )
    section_style = ParagraphStyle(
        "MFSection", parent=styles["Heading2"],
        fontSize=14, textColor=colors.white,
        spaceAfter=4, spaceBefore=14,
        backColor=BLUE, borderPad=6,
        leftIndent=-5, rightIndent=-5,
    )
    body_style = ParagraphStyle(
        "MFBody", parent=styles["Normal"],
        fontSize=10, textColor=colors.HexColor("#1E293B"),
        spaceAfter=6, leading=15, alignment=TA_JUSTIFY,
    )
    bullet_style = ParagraphStyle(
        "MFBullet", parent=styles["Normal"],
        fontSize=10, textColor=colors.HexColor("#1E293B"),
        spaceAfter=3, leftIndent=16, bulletIndent=0,
        leading=14,
    )

    story = []

    # Header
    story.append(Paragraph(f"🧠 {topic}", title_style))
    story.append(Paragraph(
        f"MindAuro Study Notes  •  Generated {datetime.now().strftime('%B %d, %Y')}",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=2, color=PURPLE, spaceAfter=12))

    def section(title: str, color=BLUE):
        sc = ParagraphStyle(
            f"SC_{title}", parent=styles["Heading2"],
            fontSize=13, textColor=colors.white,
            spaceAfter=4, spaceBefore=12,
            backColor=color, borderPad=6,
        )
        story.append(Paragraph(f"  {title}", sc))

    def body(text: str):
        story.append(Paragraph(text, body_style))

    def bullets(items: list):
        for item in items:
            story.append(Paragraph(f"• {item}", bullet_style))

    # Definition
    section("📖 Definition", SECTION_COLORS["Definition"])
    body(content.get("definition", ""))

    # Advantages
    section("✅ Advantages", SECTION_COLORS["Advantages"])
    adv = content.get("advantages", [])
    bullets([str(a).lstrip("•-* ") for a in adv])

    # Disadvantages
    section("⚠️ Disadvantages", SECTION_COLORS["Disadvantages"])
    dis = content.get("disadvantages", [])
    bullets([str(d).lstrip("•-* ") for d in dis])

    # Importance
    section("⭐ Importance", SECTION_COLORS["Importance"])
    body(content.get("importance", ""))

    # Examples
    section("💡 Real-World Examples", SECTION_COLORS["Examples"])
    for ex in content.get("examples", []):
        if isinstance(ex, dict):
            story.append(Paragraph(f"<b>{ex.get('title','')}</b>: {ex.get('description','')}", bullet_style))
        else:
            story.append(Paragraph(f"• {ex}", bullet_style))

    # Applications
    section("🚀 Applications", SECTION_COLORS["Applications"])
    for app in content.get("applications", []):
        if isinstance(app, dict):
            story.append(Paragraph(f"<b>{app.get('field','')}</b>: {app.get('description','')}", bullet_style))
        else:
            story.append(Paragraph(f"• {app}", bullet_style))

    # Future Scope
    section("🔮 Future Scope", SECTION_COLORS["Future Scope"])
    body(content.get("future_scope", ""))

    # Detailed Explanation
    story.append(PageBreak())
    section("📝 Detailed Explanation", SECTION_COLORS["Detailed Notes"])
    body(content.get("explanation", ""))

    # Related Concepts
    section("🔗 Related Concepts", SECTION_COLORS["Related Concepts"])
    for rel in content.get("related", []):
        if isinstance(rel, dict):
            story.append(Paragraph(
                f"<b>{rel.get('concept','')}</b>: {rel.get('relation','')}",
                bullet_style
            ))
        else:
            story.append(Paragraph(f"• {rel}", bullet_style))

    # Quiz section
    if quiz:
        story.append(PageBreak())
        section("🎯 Quiz & Practice", PURPLE)

        if quiz.get("mcqs"):
            story.append(Paragraph("<b>Multiple Choice Questions</b>", body_style))
            for i, q in enumerate(quiz["mcqs"], 1):
                story.append(Paragraph(f"<b>Q{i}.</b> {q.get('question','')}", body_style))
                for opt in q.get("options", []):
                    story.append(Paragraph(f"   {opt}", bullet_style))
                story.append(Paragraph(f"<i>Answer: {q.get('answer','')} — {q.get('explanation','')}</i>", bullet_style))
                story.append(Spacer(1, 4))

        if quiz.get("flashcards"):
            story.append(Spacer(1, 8))
            story.append(Paragraph("<b>Flashcards</b>", body_style))
            for fc in quiz["flashcards"]:
                story.append(Paragraph(f"Q: {fc.get('front','')}  →  A: {fc.get('back','')}", bullet_style))

        if quiz.get("summary"):
            story.append(Spacer(1, 8))
            story.append(Paragraph("<b>Summary</b>", body_style))
            body(quiz.get("summary", ""))

    doc.build(story)
    return buf.getvalue()


def export_notes_txt(topic: str, content: dict) -> str:
    lines = [
        f"{'='*60}",
        f"  MindAuro — {topic.upper()}",
        f"  Generated: {datetime.now().strftime('%B %d, %Y %H:%M')}",
        f"{'='*60}\n",
    ]

    def section(title):
        lines.append(f"\n{'─'*50}")
        lines.append(f"  {title}")
        lines.append(f"{'─'*50}")

    section("DEFINITION")
    lines.append(content.get("definition", ""))

    section("ADVANTAGES")
    for a in content.get("advantages", []):
        lines.append(f"  • {str(a).lstrip('•-* ')}")

    section("DISADVANTAGES")
    for d in content.get("disadvantages", []):
        lines.append(f"  • {str(d).lstrip('•-* ')}")

    section("IMPORTANCE")
    lines.append(content.get("importance", ""))

    section("REAL-WORLD EXAMPLES")
    for ex in content.get("examples", []):
        if isinstance(ex, dict):
            lines.append(f"  • {ex.get('title','')}: {ex.get('description','')}")
        else:
            lines.append(f"  • {ex}")

    section("APPLICATIONS")
    for app in content.get("applications", []):
        if isinstance(app, dict):
            lines.append(f"  • {app.get('field','')}: {app.get('description','')}")
        else:
            lines.append(f"  • {app}")

    section("FUTURE SCOPE")
    lines.append(content.get("future_scope", ""))

    section("DETAILED EXPLANATION")
    lines.append(content.get("explanation", ""))

    section("RELATED CONCEPTS")
    for rel in content.get("related", []):
        if isinstance(rel, dict):
            lines.append(f"  • {rel.get('concept','')}: {rel.get('relation','')}")
        else:
            lines.append(f"  • {rel}")

    lines.append(f"\n{'='*60}")
    lines.append("  Generated by MindAuro")
    lines.append(f"{'='*60}")

    return "\n".join(lines)


def export_notes_docx(topic: str, content: dict) -> bytes:
    if not DOCX_OK:
        raise ImportError("python-docx not installed.")

    doc = Document()

    # Styles
    doc.core_properties.title = f"MindAuro — {topic}"
    doc.core_properties.author = "MindAuro"

    # Title
    title = doc.add_heading(f"🧠 {topic}", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = RGBColor(0x7C, 0x3A, 0xED)

    doc.add_paragraph(
        f"MindAuro Study Notes  •  {datetime.now().strftime('%B %d, %Y')}"
    ).alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_heading("📖 Definition", 1)
    doc.add_paragraph(content.get("definition", ""))

    doc.add_heading("✅ Advantages", 1)
    for a in content.get("advantages", []):
        doc.add_paragraph(str(a).lstrip("•-* "), style="List Bullet")

    doc.add_heading("⚠️ Disadvantages", 1)
    for d in content.get("disadvantages", []):
        doc.add_paragraph(str(d).lstrip("•-* "), style="List Bullet")

    doc.add_heading("⭐ Importance", 1)
    doc.add_paragraph(content.get("importance", ""))

    doc.add_heading("💡 Real-World Examples", 1)
    for ex in content.get("examples", []):
        if isinstance(ex, dict):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(ex.get("title", "") + ": ").bold = True
            p.add_run(ex.get("description", ""))
        else:
            doc.add_paragraph(str(ex), style="List Bullet")

    doc.add_heading("🚀 Applications", 1)
    for app in content.get("applications", []):
        if isinstance(app, dict):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(app.get("field", "") + ": ").bold = True
            p.add_run(app.get("description", ""))
        else:
            doc.add_paragraph(str(app), style="List Bullet")

    doc.add_heading("🔮 Future Scope", 1)
    doc.add_paragraph(content.get("future_scope", ""))

    doc.add_page_break()
    doc.add_heading("📝 Detailed Explanation", 1)
    doc.add_paragraph(content.get("explanation", ""))

    doc.add_heading("🔗 Related Concepts", 1)
    for rel in content.get("related", []):
        if isinstance(rel, dict):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(rel.get("concept", "") + ": ").bold = True
            p.add_run(rel.get("relation", ""))
        else:
            doc.add_paragraph(str(rel), style="List Bullet")

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
