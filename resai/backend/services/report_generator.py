from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import io
from datetime import datetime


def generate_pdf_report(analysis_data):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle('Title', parent=styles['Title'], fontSize=18, textColor=colors.HexColor('#6c63ff'))
    story.append(Paragraph("AI Bias & Ethical Risk Analysis Report", title_style))
    story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    story.append(Paragraph("Input Text", styles['Heading2']))
    story.append(Paragraph(analysis_data.get('input_text', ''), styles['Normal']))
    story.append(Spacer(1, 0.1*inch))

    bias = analysis_data.get('bias', {})
    toxicity = analysis_data.get('toxicity', {})
    ethical = analysis_data.get('ethical_risk', {})

    summary_data = [
        ['Metric', 'Value'],
        ['Primary Bias Type', bias.get('primary_bias', 'None').title()],
        ['Bias Score', f"{bias.get('bias_score', 0) * 100:.0f}%"],
        ['Toxicity Score', f"{toxicity.get('overall', 0) * 100:.0f}%"],
        ['Ethical Risk Level', ethical.get('level', 'Low')],
    ]
    t = Table(summary_data, colWidths=[3*inch, 3*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6c63ff')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0ff')]),
    ]))
    story.append(Paragraph("Analysis Summary", styles['Heading2']))
    story.append(t)
    story.append(Spacer(1, 0.2*inch))

    story.append(Paragraph("Ethical Risk Explanation", styles['Heading2']))
    story.append(Paragraph(ethical.get('explanation', ''), styles['Normal']))
    story.append(Spacer(1, 0.1*inch))

    rewritten = analysis_data.get('rewritten_text', '')
    if rewritten and rewritten != analysis_data.get('input_text', ''):
        story.append(Paragraph("Bias-Free Rewritten Text", styles['Heading2']))
        story.append(Paragraph(rewritten, styles['Normal']))

    doc.build(story)
    buffer.seek(0)
    return buffer
