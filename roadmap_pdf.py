from io import BytesIO
from datetime import date
from html import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.graphics.shapes import Drawing, Rect, String

NAVY, INK, MUTED, LINE = "#1B2A41", "#1F2937", "#6B7280", "#D9DEE5"
RED, AMBER, GREEN = "#B42318", "#B54708", "#027A48"


def risk_color(p):
    return RED if p >= 60 else AMBER if p >= 30 else GREEN


def risk_level(p):
    return "High" if p >= 60 else "Medium" if p >= 30 else "Low"


def build_pdf(name, prob, final_prob, goal_marks, max_marks, pass_marks, pass_pct,
              message, msg_color, msg_bg, timeline, plan_items):
    """timeline: [(label, risk), ...]  |  plan_items: [(title, weeks, [bullets], target_marks, risk), ...]"""
    hx = colors.HexColor
    W = A4[0] - 36 * mm

    base = ParagraphStyle("base", fontName="Helvetica", fontSize=10, leading=14, textColor=hx(INK))
    small = ParagraphStyle("small", parent=base, fontSize=8.5, leading=12, textColor=hx(MUTED))
    h2 = ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=13,
                        textColor=hx(NAVY), spaceBefore=10, spaceAfter=6)

    story = []

    # Header band
    head = Table([[[Paragraph('<font color="white" size="22"><b>Recovery Roadmap</b></font>',
                              ParagraphStyle("t", parent=base, leading=28)),
                    Paragraph('<font color="#C9D3E0" size="10">Personal plan to lower the risk of failing the final exam</font>',
                              base)]]], colWidths=[W])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), hx(NAVY)),
                              ("LEFTPADDING", (0, 0), (-1, -1), 16), ("TOPPADDING", (0, 0), (-1, -1), 12),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 12)]))
    story += [head, Spacer(1, 8)]

    who = escape(name.strip()) if name and name.strip() else "Not specified"
    story.append(Paragraph(f"<b>Student:</b> {who} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Date:</b> {date.today():%d %b %Y} "
                           f"&nbsp;&nbsp;|&nbsp;&nbsp; <b>Pass mark:</b> {pass_pct}% ({pass_marks:g}/{max_marks})", small))
    story.append(Spacer(1, 10))

    # Summary cards
    def stat(label, value, col):
        return [Paragraph(label, ParagraphStyle("sl", parent=small)),
                Paragraph(f'<font size="20" color="{col}"><b>{value}</b></font>',
                          ParagraphStyle("sv", parent=base, leading=26))]

    summary = Table([[stat("Risk now", f"{prob:.0f}%", risk_color(prob)),
                      stat("Expected risk after 6 weeks", f"{final_prob:.0f}%", risk_color(final_prob)),
                      stat("Marks needed in next test", f"{goal_marks:g}/{max_marks}", NAVY)]],
                    colWidths=[W / 3] * 3)
    summary.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, hx(LINE)),
                                 ("INNERGRID", (0, 0), (-1, -1), 0.8, hx(LINE)),
                                 ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 12)]))
    story += [summary, Spacer(1, 10)]

    # Message box
    box = Table([[Paragraph(escape(message), ParagraphStyle("m", parent=base, textColor=hx(msg_color)))]],
                colWidths=[W])
    box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), hx(msg_bg)),
                             ("BOX", (0, 0), (-1, -1), 0.8, hx(msg_color)),
                             ("LINEBEFORE", (0, 0), (0, -1), 4, hx(msg_color)),
                             ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 8),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    story.append(box)

    # Risk progression chart
    story.append(Paragraph("How the risk should come down", h2))
    row_h = 22
    d = Drawing(W, row_h * len(timeline) + 6)
    for i, (label, v) in enumerate(timeline):
        y = row_h * (len(timeline) - i - 1) + 6
        d.add(String(0, y + 3, label, fontName="Helvetica", fontSize=9, fillColor=hx(INK)))
        d.add(Rect(70, y, W - 140, 12, fillColor=hx("#E5E7EB"), strokeColor=None))
        d.add(Rect(70, y, max(1, (W - 140) * v / 100), 12, fillColor=hx(risk_color(v)), strokeColor=None))
        d.add(String(W - 60, y + 2, f"{v:.0f}%  {risk_level(v)}", fontName="Helvetica-Bold",
                     fontSize=9, fillColor=hx(risk_color(v))))
    story.append(d)

    # Phases
    story.append(Paragraph("Step by step plan", h2))
    for title, weeks, items, target, risk in plan_items:
        head_p = Paragraph(f'<font color="white"><b>{escape(title)}</b></font> &nbsp;&nbsp;'
                           f'<font color="#C9D3E0" size="9">{escape(weeks)}</font>', base)
        bullets = [Paragraph(f"&bull; {escape(t)}", base) for t in items]
        foot = Paragraph(f'Target marks: <b>{target:g}/{max_marks} ({target / max_marks * 100:.0f}%)</b>'
                         f' &nbsp;&nbsp;&nbsp;&nbsp; Estimated risk: '
                         f'<font color="{risk_color(risk)}"><b>{risk:.0f}%</b></font>', base)
        t = Table([[head_p], [bullets], [foot]], colWidths=[W])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), hx(NAVY)),
                               ("BACKGROUND", (0, 2), (-1, 2), hx("#F5F6F8")),
                               ("BOX", (0, 0), (-1, -1), 0.8, hx(LINE)),
                               ("LINEABOVE", (0, 2), (-1, 2), 0.8, hx(LINE)),
                               ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
        story += [KeepTogether(t), Spacer(1, 8)]

    story.append(Spacer(1, 4))
    story.append(Paragraph("Estimated risks come from a machine learning model. They assume the targets are met "
                           "and no more classes are missed. This plan is guidance, not a guarantee, and does not "
                           "replace the teacher's judgement.", small))

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(hx(MUTED))
        canvas.drawString(18 * mm, 10 * mm, "EduPredict  |  Team SRJ-0055  |  Srujan Hackathon 2026")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    buf = BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=16 * mm, bottomMargin=18 * mm,
                      title="Recovery Roadmap", author="EduPredict").build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
