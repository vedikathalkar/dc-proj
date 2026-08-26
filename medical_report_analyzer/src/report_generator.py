"""
Generates a downloadable analysis report (PDF, falling back to a structured
plain-text report if PDF generation isn't available). Only includes
information actually produced by the analysis -- no fabricated conclusions.
"""

import io
from datetime import datetime

from src.config import DISCLAIMER_LONG


def build_text_report(analysis: dict) -> str:
    """analysis: the dict stored in st.session_state['analysis_result']."""
    lines = []
    lines.append("MEDICAL REPORT ANALYZER — ANALYSIS SUMMARY")
    lines.append("=" * 50)
    lines.append(f"Filename: {analysis.get('filename', 'N/A')}")
    lines.append(f"Analysis timestamp: {analysis.get('timestamp', datetime.now().isoformat(timespec='seconds'))}")
    lines.append("")

    lines.append("CLASSIFICATION")
    lines.append("-" * 50)
    prediction = analysis.get("prediction")
    confidence = analysis.get("confidence")
    if prediction:
        lines.append(f"Predicted specialty/category: {prediction}")
        lines.append(f"Confidence: {confidence:.1f}%" if confidence is not None else "Confidence score unavailable.")
    else:
        lines.append("Classification unavailable (model artifacts not found or prediction failed).")
    lines.append("")

    lines.append("EXTRACTED ENTITIES")
    lines.append("-" * 50)
    grouped = analysis.get("grouped_entities") or {}
    if grouped:
        for group, counter in grouped.items():
            lines.append(f"\n{group}:")
            for ent, count in counter.most_common():
                lines.append(f"  - {ent} ({count})")
    else:
        lines.append("No entities detected or NER model unavailable.")
    lines.append("")

    lines.append("REPORT STATISTICS")
    lines.append("-" * 50)
    lines.append(f"Word count: {analysis.get('word_count', 'N/A')}")
    lines.append(f"Character count: {analysis.get('char_count', 'N/A')}")
    lines.append(f"Total entities detected: {analysis.get('entity_count', 0)}")
    lines.append("")

    lines.append("DISCLAIMER")
    lines.append("-" * 50)
    lines.append(DISCLAIMER_LONG)

    return "\n".join(lines)


def build_pdf_report(analysis: dict) -> bytes:
    """
    Build a simple PDF version of the same content using reportlab.
    Returns None (caller should fall back to the text report) if reportlab
    isn't installed or PDF generation fails for any reason.
    """
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    except ImportError:
        return None

    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=LETTER, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], textColor=colors.HexColor("#3E7CB1"))
        heading_style = ParagraphStyle("HeadingCustom", parent=styles["Heading2"], textColor=colors.HexColor("#2E333A"))
        body_style = styles["BodyText"]
        muted_style = ParagraphStyle("Muted", parent=styles["BodyText"], textColor=colors.HexColor("#6B7280"), fontSize=9)

        story = []
        story.append(Paragraph("Medical Report Analyzer — Analysis Summary", title_style))
        story.append(Spacer(1, 6))
        story.append(Paragraph(f"Filename: {analysis.get('filename', 'N/A')}", body_style))
        story.append(Paragraph(
            f"Analysis timestamp: {analysis.get('timestamp', datetime.now().isoformat(timespec='seconds'))}",
            body_style
        ))
        story.append(Spacer(1, 14))

        story.append(Paragraph("Classification", heading_style))
        prediction = analysis.get("prediction")
        confidence = analysis.get("confidence")
        if prediction:
            story.append(Paragraph(f"Predicted specialty/category: <b>{prediction}</b>", body_style))
            conf_text = f"Confidence: {confidence:.1f}%" if confidence is not None else "Confidence score unavailable."
            story.append(Paragraph(conf_text, body_style))
        else:
            story.append(Paragraph("Classification unavailable.", body_style))
        story.append(Spacer(1, 14))

        story.append(Paragraph("Extracted Entities", heading_style))
        grouped = analysis.get("grouped_entities") or {}
        if grouped:
            for group, counter in grouped.items():
                story.append(Paragraph(f"<b>{group}</b>", body_style))
                table_data = [["Entity", "Occurrences"]] + [[ent, str(c)] for ent, c in counter.most_common()]
                t = Table(table_data, colWidths=[3.5 * inch, 1.5 * inch])
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF2F8")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E3E8EE")),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                ]))
                story.append(t)
                story.append(Spacer(1, 8))
        else:
            story.append(Paragraph("No entities detected or NER model unavailable.", body_style))
        story.append(Spacer(1, 14))

        story.append(Paragraph("Report Statistics", heading_style))
        stats_table = Table([
            ["Word Count", str(analysis.get("word_count", "N/A"))],
            ["Character Count", str(analysis.get("char_count", "N/A"))],
            ["Entities Detected", str(analysis.get("entity_count", 0))],
        ], colWidths=[2.5 * inch, 2.5 * inch])
        stats_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E3E8EE")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        story.append(stats_table)
        story.append(Spacer(1, 20))

        story.append(Paragraph("Disclaimer", heading_style))
        story.append(Paragraph(DISCLAIMER_LONG, muted_style))

        doc.build(story)
        return buffer.getvalue()
    except Exception:
        return None
