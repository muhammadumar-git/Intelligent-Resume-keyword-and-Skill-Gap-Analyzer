"""Reusable Streamlit UI components for the dashboard."""

from __future__ import annotations

from typing import List

import streamlit as st

from src.models import AnalysisReport, SkillGapItem
from src.section_analyzer import SectionCheckResult


def render_hero_header(subtitle: str) -> None:
    """Render the top navy gradient banner."""
    st.markdown(
        f"""
        <div class="main-header">
            <h1>📄 Intelligent Resume Keyword &amp; Skill Gap Analyzer</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_strip(report: AnalysisReport) -> None:
    """Render the 5-column KPI summary row including Resume Structure score."""
    m = report.metrics
    sec = report.section_check
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Composite Match", f"{m.composite_match_score:.1f}%", delta=m.match_band)
    c2.metric(
        "Keyword Coverage",
        f"{m.keyword_coverage_score:.1f}%",
        delta=f"{m.matched_skill_count}/{m.total_jd_skill_count} JD skills",
    )
    c3.metric("TF-IDF Similarity", f"{m.tfidf_cosine_similarity:.1f}%", delta="Text signal")
    c4.metric(
        "Missing JD Skills",
        str(m.missing_skill_count),
        delta=f"+{m.extra_resume_skill_count} extra",
        delta_color="off",
    )
    if isinstance(sec, SectionCheckResult):
        c5.metric(
            "Resume Structure",
            f"{sec.structure_score:.0f}/100",
            delta=f"{len(sec.detected_sections)}/6 sections",
        )
    else:
        c5.metric("Resume Words", str(report.resume_word_count))


def render_formula_box(report: AnalysisReport) -> None:
    """Display the transparent weighted score equation."""
    m = report.metrics
    st.markdown(
        f"""
        <div class="formula-box">
            <strong>Transparent Score Formula:</strong>
            Composite Score = ({m.coverage_weight:.0%} &times; Keyword Coverage)
            + ({m.tfidf_weight:.0%} &times; TF-IDF Cosine Similarity)
            = ({m.coverage_weight:.2f} &times; {m.keyword_coverage_score:.1f}%)
            + ({m.tfidf_weight:.2f} &times; {m.tfidf_cosine_similarity:.1f}%)
            = <strong>{m.composite_match_score:.1f}% ({m.match_band})</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_skill_badges(items: List[SkillGapItem], css_class: str, empty_msg: str) -> None:
    """Render wrapped pill badges for a list of SkillGapItem records."""
    if not items:
        st.caption(empty_msg)
        return
    html = "".join(
        f'<span class="skill-badge {css_class}">{item.skill} '
        f'<small>({item.resume_frequency}/{item.jd_frequency})</small></span>'
        if item.jd_frequency > 0
        else f'<span class="skill-badge {css_class}">{item.skill}</span>'
        for item in items
    )
    st.markdown(html, unsafe_allow_html=True)


def render_section_health(sec: SectionCheckResult) -> None:
    """Render resume section completeness and quantification checks."""
    st.subheader(f"📐 Resume Structure & ATS Readiness ({sec.structure_score:.0f}/100)")
    col1, col2, col3 = st.columns(3)
    col1.metric("Detected Sections", f"{len(sec.detected_sections)} / 6")
    col2.metric("Quantified Metrics", str(sec.quantified_metrics_count))
    col3.metric("Bullet Lines / Words", f"{sec.bullet_count} / {sec.word_count}")

    s1, s2 = st.columns(2)
    with s1:
        st.markdown("**✅ Sections Present**")
        for s in sec.detected_sections:
            st.markdown(f"- {s}")
        if not sec.detected_sections:
            st.caption("No standard headings detected.")
    with s2:
        st.markdown("**⚠️ Sections Not Detected**")
        for s in sec.missing_sections:
            st.markdown(f"- {s}")
        if not sec.missing_sections:
            st.success("All 6 core resume sections detected!")

    st.markdown("**Structural Recommendations**")
    for rec in sec.recommendations:
        st.info(rec)


def render_disclaimer(text: str) -> None:
    """Render the ethical / guidance-only disclaimer banner."""
    st.markdown(
        f'<div class="disclaimer-box"><strong>Disclaimer:</strong> {text}</div>',
        unsafe_allow_html=True,
    )
