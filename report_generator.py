"""Downloadable PDF analysis report (built in memory with ReportLab)."""
import io
from datetime import date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

DISCLAIMER = ("Match scores are estimates for guidance, not recruiter decisions. "
              "A missing keyword does not always mean missing ability.")


def build_pdf_report(target: str, selected, skills_by_cat: dict, results, roadmap: list) -> bytes:
    """Return the report as PDF bytes. `selected` is the target role's row from score_roles()."""
    ss = getSampleStyleSheet()
    body = ss["BodyText"]
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], textColor=colors.HexColor("#1f3a5f"), spaceBefore=12)
    small = ParagraphStyle("small", parent=body, fontSize=8, textColor=colors.grey)

    def P(text, style=body):
        return Paragraph(escape(str(text)), style)

    story = [
        Paragraph("Resume Analysis Report", ss["Title"]),
        P(f"Generated on {date.today():%d %b %Y}", small),
        Spacer(1, 10),
        P(f"Target role: {target}"),
        Paragraph(f"<b>Match score: {selected['score']:.0f}%</b> "
                  f"(skill coverage {selected['coverage']:.0f}%, similarity {selected['similarity']:.0f}%)", body),
    ]

    story.append(Paragraph("Skills found in your resume", h2))
    if skills_by_cat:
        for cat, skills in skills_by_cat.items():
            story.append(Paragraph(f"<b>{escape(cat)}:</b> {escape(', '.join(skills))}", body))
    else:
        story.append(P("No known skills were detected."))

    story.append(Paragraph("Recommended roles", h2))
    rows = [["#", "Role", "Match score"]]
    rows += [[str(i + 1), r["role"], f"{r['score']:.0f}%"] for i, r in results.head(3).iterrows()]
    table = Table(rows, colWidths=[1 * cm, 10 * cm, 3.5 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f9")]),
    ]))
    story.append(table)

    story.append(Paragraph(f"Skill gap for {escape(target)}", h2))
    story.append(Paragraph(f"<b>Already in your resume:</b> {escape(', '.join(selected['matched']) or 'None yet')}", body))
    story.append(Paragraph(f"<b>Missing or not mentioned:</b> {escape(', '.join(selected['missing']) or 'Nothing missing')}", body))

    story.append(Paragraph("Suggested learning roadmap", h2))
    if roadmap:
        for step in roadmap:
            story.append(Paragraph(f"<b>Week {step['week']}:</b> {escape(' + '.join(step['topics']))}<br/>"
                                   f"<i>{escape(step['practice'])}</i>", body))
            story.append(Spacer(1, 4))
    else:
        story.append(P("You cover every listed skill for this role."))

    story += [Spacer(1, 16), P(DISCLAIMER, small)]

    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, title="Resume Analysis Report",
                      leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm).build(story)
    return buf.getvalue()
