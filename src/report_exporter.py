"""Backend module: Exports structured skill-gap reports to PDF, JSON, and CSV."""

from __future__ import annotations

import io
import json
from dataclasses import asdict
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .models import AnalysisReport


class ReportExporter:
    """Exports an AnalysisReport into downloadable JSON or formatted PDF bytes."""

    NAVY = colors.HexColor("#1B365D")
    LIGHT_BG = colors.HexColor("#F4F7FA")
    BORDER = colors.HexColor("#D0DCE7")

    @staticmethod
    def to_json_bytes(report: AnalysisReport) -> bytes:
        """Serialize the full analysis report into pretty-printed UTF-8 JSON bytes."""
        payload = {
            "resume_filename": report.resume_filename,
            "resume_word_count": report.resume_word_count,
            "jd_word_count": report.jd_word_count,
            "metrics": asdict(report.metrics),
            "matched_skills": [asdict(x) for x in report.matched_skills],
            "missing_skills": [asdict(x) for x in report.missing_skills],
            "underrepresented_skills": [asdict(x) for x in report.underrepresented_skills],
            "category_summaries": [asdict(c) for c in report.category_summaries],
            "actionable_suggestions": report.actionable_suggestions,
            "warnings": report.warnings,
            "disclaimer": report.disclaimer,
        }
        return json.dumps(payload, indent=2).encode("utf-8")

    @classmethod
    def to_pdf_bytes(cls, report: AnalysisReport, job_label: Optional[str] = None) -> bytes:
        """Generate a clean downloadable 1-2 page PDF summary of the skill-gap report."""
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf,
            pagesize=A4,
            leftMargin=0.7 * inch,
            rightMargin=0.7 * inch,
            topMargin=0.7 * inch,
            bottomMargin=0.7 * inch,
            title=f"Skill Gap Report - {report.resume_filename}",
        )
        base = getSampleStyleSheet()
        h1 = ParagraphStyle("H1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=15, textColor=cls.NAVY, spaceAfter=6)
        h2 = ParagraphStyle("H2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11, textColor=cls.NAVY, spaceBefore=10, spaceAfter=4)
        body = ParagraphStyle("Body", parent=base["Normal"], fontName="Helvetica", fontSize=9.2, leading=13.2, spaceAfter=4)
        cell = ParagraphStyle("Cell", parent=base["Normal"], fontName="Helvetica", fontSize=8.3, leading=11)
        cell_hdr = ParagraphStyle("CellHdr", parent=base["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)

        m = report.metrics
        story = [
            Paragraph("Intelligent Resume Keyword &amp; Skill Gap Report", h1),
            Paragraph(
                f"<b>Resume:</b> {report.resume_filename} &nbsp;|&nbsp; "
                f"<b>Target Role:</b> {job_label or 'Job Description'} &nbsp;|&nbsp; "
                f"<b>Match Band:</b> {m.match_band}",
                body,
            ),
            Spacer(1, 6),
        ]

        kpi_rows = [
            [Paragraph(t, cell_hdr) for t in ["Composite Match", "Keyword Coverage", "TF-IDF Similarity", "Matched / JD", "Missing"]],
            [
                Paragraph(f"<b>{m.composite_match_score:.1f}%</b>", cell),
                Paragraph(f"{m.keyword_coverage_score:.1f}%", cell),
                Paragraph(f"{m.tfidf_cosine_similarity:.1f}%", cell),
                Paragraph(f"{m.matched_skill_count} / {m.total_jd_skill_count}", cell),
                Paragraph(f"{m.missing_skill_count}", cell),
            ],
        ]
        kpi_tbl = Table(kpi_rows, colWidths=[1.35 * inch, 1.35 * inch, 1.35 * inch, 1.3 * inch, 1.2 * inch])
        kpi_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), cls.NAVY),
                    ("BACKGROUND", (0, 1), (-1, 1), cls.LIGHT_BG),
                    ("GRID", (0, 0), (-1, -1), 0.5, cls.BORDER),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(kpi_tbl)

        story.append(Paragraph("Actionable Skill-Gap Suggestions", h2))
        for idx, tip in enumerate(report.actionable_suggestions, start=1):
            story.append(Paragraph(f"{idx}. {tip}", body))

        if report.missing_skills:
            story.append(Paragraph(f"Missing Skills ({len(report.missing_skills)})", h2))
            miss_rows = [[Paragraph(t, cell_hdr) for t in ["Skill", "Category", "Priority", "Recommendation"]]]
            for item in report.missing_skills[:20]:
                miss_rows.append(
                    [
                        Paragraph(item.skill, cell),
                        Paragraph(item.category, cell),
                        Paragraph(item.priority, cell),
                        Paragraph(item.recommendation, cell),
                    ]
                )
            miss_tbl = Table(miss_rows, colWidths=[1.2 * inch, 1.45 * inch, 0.7 * inch, 3.2 * inch], repeatRows=1)
            miss_tbl.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), cls.NAVY),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, cls.LIGHT_BG]),
                        ("GRID", (0, 0), (-1, -1), 0.4, cls.BORDER),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 4),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                        ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            story.append(miss_tbl)

        if report.matched_skills:
            story.append(Paragraph(f"Matched Skills ({len(report.matched_skills)})", h2))
            matched_str = ", ".join(x.skill for x in report.matched_skills)
            story.append(Paragraph(matched_str, body))

        story.append(Spacer(1, 10))
        story.append(Paragraph(f"<i>Disclaimer: {report.disclaimer}</i>", body))
        doc.build(story)
        return buf.getvalue()
