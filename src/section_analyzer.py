"""Backend module: Resume structure, section completeness, and quantification analyzer."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class SectionCheckResult:
    """Represents structural quality and section-presence checks for a resume."""

    detected_sections: List[str]
    missing_sections: List[str]
    quantified_metrics_count: int
    bullet_count: int
    word_count: int
    structure_score: float  # 0.0 to 100.0
    recommendations: List[str] = field(default_factory=list)


class ResumeSectionAnalyzer:
    """Evaluates resume section completeness and measurable-impact hygiene."""

    SECTION_PATTERNS: Dict[str, re.Pattern[str]] = {
        "Summary / Objective": re.compile(
            r"\b(summary|professional summary|profile|objective|about me)\b", re.I
        ),
        "Skills": re.compile(
            r"\b(technical skills|skills|core competencies|technologies|tools)\b", re.I
        ),
        "Projects": re.compile(
            r"\b(projects|key projects|academic projects|personal projects)\b", re.I
        ),
        "Experience": re.compile(
            r"\b(experience|work experience|employment|internship|internships)\b", re.I
        ),
        "Education": re.compile(
            r"\b(education|academic background|qualifications|university|degree)\b", re.I
        ),
        "Certifications / Achievements": re.compile(
            r"\b(certifications|certificates|achievements|awards|honors)\b", re.I
        ),
    }

    _METRIC_PATTERN = re.compile(
        r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*(?:%|\+|(?:percent|x|k|m|ms|seconds|hours|users|records|rows|models)\b)",
        re.I,
    )
    _BULLET_LINE_PATTERN = re.compile(r"^\s*(?:[-•●▪*]|\d+\.)\s+", re.M)

    def analyze(self, raw_text: str) -> SectionCheckResult:
        """Analyze raw resume text for key sections, bullet structure, and quantified outcomes."""
        if not raw_text or not raw_text.strip():
            return SectionCheckResult(
                detected_sections=[],
                missing_sections=list(self.SECTION_PATTERNS.keys()),
                quantified_metrics_count=0,
                bullet_count=0,
                word_count=0,
                structure_score=0.0,
                recommendations=["Provide a resume with clear section headings."],
            )

        detected: List[str] = []
        missing: List[str] = []
        for section_name, pattern in self.SECTION_PATTERNS.items():
            if pattern.search(raw_text):
                detected.append(section_name)
            else:
                missing.append(section_name)

        metrics_found = len(self._METRIC_PATTERN.findall(raw_text))
        bullets_found = len(self._BULLET_LINE_PATTERN.findall(raw_text))
        word_count = len(raw_text.split())

        # Weighted structure score (transparent 0-100):
        # 60% section coverage, 20% quantified impact, 20% length & bullet readability
        section_pts = (len(detected) / len(self.SECTION_PATTERNS)) * 60.0
        metric_pts = min(metrics_found / 3.0, 1.0) * 20.0
        length_pts = 10.0 if 120 <= word_count <= 900 else (5.0 if word_count >= 60 else 2.0)
        bullet_pts = 10.0 if bullets_found >= 3 else (5.0 if bullets_found >= 1 else 2.0)
        score = round(min(section_pts + metric_pts + length_pts + bullet_pts, 100.0), 1)

        recs: List[str] = []
        if "Skills" in missing:
            recs.append("Add a dedicated 'Technical Skills' section for quick keyword scanning.")
        if "Projects" in missing and "Experience" in missing:
            recs.append("Include a 'Projects' or 'Experience' section showing applied skills.")
        if "Education" in missing:
            recs.append("Add an 'Education' section with degree, institution, and expected graduation.")
        if metrics_found < 2:
            recs.append(
                "Quantify your project achievements with numbers or percentages "
                "(e.g., 'Improved accuracy to 89%' or 'Processed 10,000+ rows')."
            )
        if word_count < 120:
            recs.append(
                f"Resume length is short ({word_count} words). Expand project descriptions with tools and outcomes."
            )
        elif word_count > 950:
            recs.append(
                f"Resume is lengthy ({word_count} words). Consider tightening into concise, high-impact bullets."
            )
        if not recs:
            recs.append("Resume structure looks well-organized with clear sections and measurable impact.")

        return SectionCheckResult(
            detected_sections=detected,
            missing_sections=missing,
            quantified_metrics_count=metrics_found,
            bullet_count=bullets_found,
            word_count=word_count,
            structure_score=score,
            recommendations=recs,
        )
