"""Feature 5: Interactive Streamlit Dashboard for the Intelligent Resume Keyword & Skill Gap Analyzer."""

from __future__ import annotations

from pathlib import Path
from typing import List

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src import (
    AnalysisReport,
    ChartGenerator,
    DocumentParseError,
    ResumeAnalysisPipeline,
    SkillGapItem,
)

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "sample_data"

st.set_page_config(
    page_title="Intelligent Resume Keyword & Skill Gap Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom subtle styling for a clean, readable academic/professional dashboard
st.markdown(
    """
    <style>
        .main-header {
            background: linear-gradient(90deg, #1B365D 0%, #2E86AB 100%);
            padding: 1.25rem 1.5rem;
            border-radius: 10px;
            color: white;
            margin-bottom: 1.2rem;
        }
        .main-header h1 {
            margin: 0;
            font-size: 1.75rem;
            color: white;
        }
        .main-header p {
            margin: 0.35rem 0 0 0;
            font-size: 0.95rem;
            opacity: 0.92;
        }
        .skill-badge {
            display: inline-block;
            padding: 0.28rem 0.68rem;
            margin: 0.2rem 0.25rem 0.2rem 0;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .badge-matched {
            background-color: #E3F6F3;
            color: #166B60;
            border: 1px solid #2A9D8F;
        }
        .badge-missing {
            background-color: #FDECE8;
            color: #A83A21;
            border: 1px solid #E76F51;
        }
        .badge-under {
            background-color: #FFF8E1;
            color: #8A6200;
            border: 1px solid #E9C46A;
        }
        .badge-extra {
            background-color: #EDF2F7;
            color: #2D3748;
            border: 1px solid #CBD5E0;
        }
        .formula-box {
            background-color: #F4F7FA;
            border-left: 4px solid #1B365D;
            padding: 0.8rem 1rem;
            border-radius: 6px;
            font-size: 0.9rem;
            color: #1E293B;
            margin: 0.6rem 0 1rem 0;
        }
        .disclaimer-box {
            background-color: #FFF9EB;
            border: 1px solid #F0D58C;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            font-size: 0.86rem;
            color: #5C4710;
            margin-top: 1rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_skill_badges(items: List[SkillGapItem], css_class: str, empty_msg: str) -> None:
    """Render a wrapped set of skill pills."""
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


def load_sample_presets() -> dict:
    """Return available local sample resume + job description pairs."""
    presets = {
        "None (Upload Your Own)": None,
        "Sample 1: Data Scientist Resume (PDF) vs. Data Scientist JD": {
            "resume": SAMPLE_DIR / "sample_resume_data_scientist.pdf",
            "jd": SAMPLE_DIR / "sample_jd_data_scientist.txt",
        },
        "Sample 2: ML Engineer Resume (DOCX) vs. AI / ML Intern JD": {
            "resume": SAMPLE_DIR / "sample_resume_ml_engineer.docx",
            "jd": SAMPLE_DIR / "sample_jd_ai_intern.txt",
        },
    }
    return presets


def render_results(report: AnalysisReport) -> None:
    """Render the full interactive analysis dashboard."""
    metrics = report.metrics

    # Warnings banner (e.g., short text, no dictionary skills)
    for warn in report.warnings:
        st.warning(warn)

    # Top KPI Metrics Strip
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        label="Composite Match Score",
        value=f"{metrics.composite_match_score:.1f}%",
        delta=metrics.match_band,
    )
    c2.metric(
        label="Keyword Coverage Score",
        value=f"{metrics.keyword_coverage_score:.1f}%",
        delta=f"{metrics.matched_skill_count}/{metrics.total_jd_skill_count} JD skills",
    )
    c3.metric(
        label="TF-IDF Cosine Similarity",
        value=f"{metrics.tfidf_cosine_similarity:.1f}%",
        delta="Text-level signal",
    )
    c4.metric(
        label="Missing JD Skills",
        value=str(metrics.missing_skill_count),
        delta=f"+{metrics.extra_resume_skill_count} additional in resume",
        delta_color="off",
    )

    # Transparent Scoring Formula Explanation
    st.markdown(
        f"""
        <div class="formula-box">
            <strong>Transparent Score Formula:</strong>
            Composite Score = ({metrics.coverage_weight:.0%} &times; Keyword Coverage)
            + ({metrics.tfidf_weight:.0%} &times; TF-IDF Cosine Similarity)
            = ({metrics.coverage_weight:.2f} &times; {metrics.keyword_coverage_score:.1f}%)
            + ({metrics.tfidf_weight:.2f} &times; {metrics.tfidf_cosine_similarity:.1f}%)
            = <strong>{metrics.composite_match_score:.1f}% ({metrics.match_band})</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

    view_param = st.query_params.get("view", "").lower()
    tab_specs = [
        ("analytics", "📊 Visual Analytics"),
        ("gaps", "🎯 Skill-Gap Report & Suggestions"),
        ("tables", "📋 Detailed Tables & Export"),
        ("text", "🔍 Preprocessed Text Inspector"),
    ]
    if view_param in {"analytics", "gaps", "tables", "text"}:
        tab_specs.sort(key=lambda item: 0 if item[0] == view_param else 1)

    tabs = st.tabs([label for _, label in tab_specs])
    tab_map = {key: tab for (key, _), tab in zip(tab_specs, tabs)}
    tab_charts = tab_map["analytics"]
    tab_gaps = tab_map["gaps"]
    tab_data = tab_map["tables"]
    tab_text = tab_map["text"]

    with tab_charts:
        col_left, col_right = st.columns([1.35, 1])
        with col_left:
            fig_score = ChartGenerator.score_breakdown_chart(report)
            st.pyplot(fig_score, use_container_width=True)
            plt.close(fig_score)
        with col_right:
            fig_donut = ChartGenerator.skill_distribution_chart(report)
            st.pyplot(fig_donut, use_container_width=True)
            plt.close(fig_donut)

        st.divider()
        col_cat, col_freq = st.columns(2)
        with col_cat:
            fig_cat = ChartGenerator.category_coverage_chart(report.category_summaries)
            st.pyplot(fig_cat, use_container_width=True)
            plt.close(fig_cat)
        with col_freq:
            fig_freq = ChartGenerator.skill_frequency_comparison_chart(
                report.matched_skills, report.missing_skills
            )
            st.pyplot(fig_freq, use_container_width=True)
            plt.close(fig_freq)

    with tab_gaps:
        st.subheader("Actionable Skill-Gap Suggestions")
        for idx, tip in enumerate(report.actionable_suggestions, start=1):
            st.info(f"**{idx}.** {tip}")

        g_col1, g_col2 = st.columns(2)
        with g_col1:
            st.subheader(f"✅ Matched Skills ({len(report.matched_skills)})")
            st.caption("Badge counts show (Resume mentions / JD mentions).")
            render_skill_badges(
                report.matched_skills,
                "badge-matched",
                "No matched dictionary skills found.",
            )

            st.subheader(
                f"⚠️ Underrepresented Skills ({len(report.underrepresented_skills)})"
            )
            st.caption(
                "Skills emphasized multiple times in the JD but mentioned only once in your resume."
            )
            render_skill_badges(
                report.underrepresented_skills,
                "badge-under",
                "No underrepresented skills flagged.",
            )

        with g_col2:
            st.subheader(f"❌ Missing Skills ({len(report.missing_skills)})")
            st.caption("Sorted by JD mention frequency (highest priority first).")
            render_skill_badges(
                report.missing_skills,
                "badge-missing",
                "Great! No dictionary skills from the JD are missing.",
            )

            st.subheader(
                f"➕ Additional Resume Skills ({len(report.additional_resume_skills)})"
            )
            st.caption("Skills present in your resume that were not listed in this JD.")
            render_skill_badges(
                report.additional_resume_skills,
                "badge-extra",
                "No extra dictionary skills detected.",
            )

    with tab_data:
        st.subheader("Complete Skill Comparison Table")
        df = ResumeAnalysisPipeline.report_to_dataframe(report)
        if not df.empty:
            status_filter = st.multiselect(
                "Filter by Status",
                options=sorted(df["Status"].unique().tolist()),
                default=sorted(df["Status"].unique().tolist()),
            )
            filtered_df = df[df["Status"].isin(status_filter)]
            st.dataframe(filtered_df, use_container_width=True, hide_index=True)

            csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Download Skill-Gap Report (CSV)",
                data=csv_bytes,
                file_name=f"skill_gap_report_{Path(report.resume_filename).stem}.csv",
                mime="text/csv",
            )
        else:
            st.info("No dictionary skills were detected to populate the table.")

        st.divider()
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            st.subheader("Category Coverage Summary")
            if report.category_summaries:
                cat_df = pd.DataFrame(
                    [
                        {
                            "Category": c.category,
                            "JD Skills": c.jd_skills,
                            "Matched": c.matched_skills,
                            "Missing": c.missing_skills,
                            "Coverage (%)": c.coverage_percent,
                        }
                        for c in report.category_summaries
                    ]
                )
                st.dataframe(cat_df, use_container_width=True, hide_index=True)
            else:
                st.caption("No category summary available.")

        with t_col2:
            st.subheader("Top Job Description TF-IDF Keywords")
            if report.top_jd_keywords:
                st.dataframe(
                    pd.DataFrame(report.top_jd_keywords),
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.caption("No TF-IDF keywords available.")

    with tab_text:
        meta = report.metadata or {}
        st.caption(
            f"**Resume:** `{report.resume_filename}` | "
            f"**Type:** {meta.get('file_type', 'N/A')} | "
            f"**Pages:** {meta.get('page_count', 1)} | "
            f"**Resume Words:** {report.resume_word_count} | "
            f"**JD Words:** {report.jd_word_count} | "
            f"**Dictionary Size:** {meta.get('dictionary_size', 0)} skills"
        )
        i_col1, i_col2 = st.columns(2)
        with i_col1:
            st.markdown("**Normalized Resume Text**")
            st.text_area(
                "Normalized Resume",
                value=report.resume_cleaned_text,
                height=240,
                disabled=True,
                label_visibility="collapsed",
            )
        with i_col2:
            st.markdown("**Normalized Job Description Text**")
            st.text_area(
                "Normalized JD",
                value=report.jd_cleaned_text,
                height=240,
                disabled=True,
                label_visibility="collapsed",
            )

    st.markdown(
        f'<div class="disclaimer-box"><strong>Disclaimer:</strong> {report.disclaimer}</div>',
        unsafe_allow_html=True,
    )


def main() -> None:
    """Main Streamlit application entrypoint."""
    st.markdown(
        """
        <div class="main-header">
            <h1>📄 Intelligent Resume Keyword & Skill Gap Analyzer</h1>
            <p>COMP-212L: Programming for AI Lab &mdash; PAF-IAST | Modular OOP Python &amp; Scikit-learn Dashboard</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("⚙️ Configuration")
        coverage_pct = st.slider(
            "Keyword Coverage Weight (%)",
            min_value=50,
            max_value=90,
            value=70,
            step=5,
            help="Remaining weight is assigned to TF-IDF Cosine Similarity.",
        )
        coverage_weight = coverage_pct / 100.0
        tfidf_weight = round(1.0 - coverage_weight, 2)
        st.caption(
            f"Active weights: **{coverage_pct}%** Keyword Coverage + **{100 - coverage_pct}%** TF-IDF Similarity"
        )

        st.divider()
        st.header("🧪 Quick Demo Presets")
        presets = load_sample_presets()
        preset_keys = list(presets.keys())
        preset_param = st.query_params.get("preset", "").lower()
        default_preset_idx = 0
        if preset_param == "sample1" and len(preset_keys) > 1:
            default_preset_idx = 1
        elif preset_param == "sample2" and len(preset_keys) > 2:
            default_preset_idx = 2

        selected_preset = st.selectbox(
            "Load a sample Resume + JD pair:",
            options=preset_keys,
            index=default_preset_idx,
        )

        st.divider()
        st.markdown(
            """
            **Project Team (BS AI - Orange)**
            - Muhammad Umar (`B25F0937AI198`)
            - Malak Khalilullah Khan (`B25F2146AI020`)
            - Anees Ahmed (`B25F1833AI025`)
            """
        )

    preset_data = presets[selected_preset]
    default_jd = ""
    if preset_data and preset_data["jd"].exists():
        default_jd = preset_data["jd"].read_text(encoding="utf-8")

    in_col1, in_col2 = st.columns([1, 1.35])
    with in_col1:
        st.subheader("1. Upload Resume (PDF or DOCX)")
        uploaded_file = st.file_uploader(
            "Choose a text-based PDF or DOCX resume",
            type=["pdf", "docx"],
            help="Supports .pdf and .docx files up to 10 MB.",
        )
        if preset_data and uploaded_file is None:
            st.info(
                f"Using preset resume: **{preset_data['resume'].name}** "
                "(upload a file above to override)."
            )

    with in_col2:
        st.subheader("2. Paste Job Description")
        jd_text = st.text_area(
            "Paste the target job description here",
            value=default_jd,
            height=190,
            placeholder="Paste role responsibilities, required technical skills, tools, and qualifications...",
        )

    analyze_clicked = st.button(
        "🚀 Analyze Resume & Skill Gaps",
        type="primary",
        use_container_width=True,
    )

    # Also auto-run when a sample preset is chosen for effortless demonstration
    should_run = analyze_clicked or (preset_data is not None and uploaded_file is None)

    if should_run:
        pipeline = ResumeAnalysisPipeline(
            coverage_weight=coverage_weight,
            tfidf_weight=tfidf_weight,
        )
        try:
            if uploaded_file is not None:
                report = pipeline.analyze_uploaded_file(
                    uploaded_file, uploaded_file.name, jd_text
                )
            elif preset_data is not None:
                report = pipeline.analyze_file_path(preset_data["resume"], jd_text)
            else:
                st.error(
                    "Please upload a PDF or DOCX resume (or select a Quick Demo Preset in the sidebar) before running the analysis."
                )
                return

            st.divider()
            render_results(report)

        except DocumentParseError as exc:
            st.error(f"Input Validation / Parsing Error: {exc}")
        except Exception as exc:
            st.error(f"An unexpected error occurred during analysis: {exc}")
    else:
        st.info(
            "Upload a **PDF** or **DOCX** resume and paste a **Job Description**, "
            "or choose a **Quick Demo Preset** from the sidebar to see the full dashboard in action."
        )


if __name__ == "__main__":
    main()
