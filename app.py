"""Full-Framework Interactive Streamlit Application for the Intelligent Resume Keyword & Skill Gap Analyzer."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src import (
    AnalysisHistoryStore,
    AnalysisReport,
    ChartGenerator,
    DocumentParseError,
    ReportExporter,
    ResumeAnalysisPipeline,
    ResumeParser,
    SkillExtractor,
)
from ui import (
    inject_custom_css,
    render_disclaimer,
    render_formula_box,
    render_hero_header,
    render_kpi_strip,
    render_section_health,
    render_skill_badges,
)

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DIR = BASE_DIR / "sample_data"

st.set_page_config(
    page_title="Intelligent Resume Keyword & Skill Gap Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_custom_css()


def load_sample_presets() -> Dict[str, dict | None]:
    """Return built-in sample resume + job description pairs."""
    return {
        "None (Upload or Paste Your Own)": None,
        "Sample 1: Data Scientist Resume (PDF) vs. Data Scientist JD": {
            "role": "Junior Data Scientist",
            "resume": SAMPLE_DIR / "sample_resume_data_scientist.pdf",
            "jd": SAMPLE_DIR / "sample_jd_data_scientist.txt",
        },
        "Sample 2: ML Engineer Resume (DOCX) vs. AI / ML Intern JD": {
            "role": "AI / ML Engineering Intern",
            "resume": SAMPLE_DIR / "sample_resume_ml_engineer.docx",
            "jd": SAMPLE_DIR / "sample_jd_ai_intern.txt",
        },
    }


def render_analysis_dashboard(report: AnalysisReport, job_label: str) -> None:
    """Render the full 5-tab interactive analytics & skill-gap dashboard."""
    for warn in report.warnings:
        st.warning(warn)

    render_kpi_strip(report)
    render_formula_box(report)

    view_param = st.query_params.get("view", "").lower()
    tab_specs = [
        ("analytics", "📊 Visual Analytics"),
        ("gaps", "🎯 Skill-Gap & Roadmap"),
        ("structure", "📐 Resume Structure"),
        ("tables", "📋 Tables & Export"),
        ("text", "🔍 Text Inspector"),
    ]
    if view_param in {"analytics", "gaps", "structure", "tables", "text"}:
        tab_specs.sort(key=lambda item: 0 if item[0] == view_param else 1)

    tabs = st.tabs([label for _, label in tab_specs])
    tab_map = {key: tab for (key, _), tab in zip(tab_specs, tabs)}

    with tab_map["analytics"]:
        c1, c2 = st.columns([1.35, 1])
        with c1:
            fig = ChartGenerator.score_breakdown_chart(report)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        with c2:
            fig = ChartGenerator.skill_distribution_chart(report)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        st.divider()
        c3, c4 = st.columns(2)
        with c3:
            fig = ChartGenerator.category_coverage_chart(report.category_summaries)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        with c4:
            fig = ChartGenerator.category_radar_chart(report.category_summaries)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

        st.divider()
        fig = ChartGenerator.skill_frequency_comparison_chart(
            report.matched_skills, report.missing_skills
        )
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)

    with tab_map["gaps"]:
        st.subheader("Actionable Skill-Gap Suggestions")
        for idx, tip in enumerate(report.actionable_suggestions, start=1):
            st.info(f"**{idx}.** {tip}")

        g1, g2 = st.columns(2)
        with g1:
            st.subheader(f"✅ Matched Skills ({len(report.matched_skills)})")
            st.caption("Counts show (Resume mentions / JD mentions).")
            render_skill_badges(report.matched_skills, "badge-matched", "No matched skills.")

            st.subheader(f"⚠️ Underrepresented Skills ({len(report.underrepresented_skills)})")
            st.caption("Emphasized 2+ times in JD but mentioned once in resume.")
            render_skill_badges(
                report.underrepresented_skills, "badge-under", "No underrepresented skills flagged."
            )

        with g2:
            st.subheader(f"❌ Missing Skills ({len(report.missing_skills)})")
            st.caption("Prioritized by JD mention frequency.")
            render_skill_badges(report.missing_skills, "badge-missing", "No missing JD skills!")

            st.subheader(f"➕ Additional Resume Skills ({len(report.additional_resume_skills)})")
            st.caption("Extra skills on your resume not explicitly requested in this JD.")
            render_skill_badges(report.additional_resume_skills, "badge-extra", "No extra skills.")

    with tab_map["structure"]:
        if report.section_check is not None:
            render_section_health(report.section_check)
        else:
            st.info("Structure analysis is not available for this run.")

    with tab_map["tables"]:
        st.subheader("Complete Skill Comparison Table & Exports")
        df = ResumeAnalysisPipeline.report_to_dataframe(report)
        if not df.empty:
            status_filter = st.multiselect(
                "Filter by Status",
                options=sorted(df["Status"].unique().tolist()),
                default=sorted(df["Status"].unique().tolist()),
            )
            filtered_df = df[df["Status"].isin(status_filter)]
            st.dataframe(filtered_df, use_container_width=True, hide_index=True)

            e1, e2, e3 = st.columns(3)
            stem = Path(report.resume_filename).stem
            e1.download_button(
                "⬇️ Download CSV Report",
                data=filtered_df.to_csv(index=False).encode("utf-8"),
                file_name=f"skill_gap_{stem}.csv",
                mime="text/csv",
                use_container_width=True,
            )
            e2.download_button(
                "📄 Download PDF Summary",
                data=ReportExporter.to_pdf_bytes(report, job_label=job_label),
                file_name=f"skill_gap_{stem}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
            e3.download_button(
                "🧾 Download JSON Report",
                data=ReportExporter.to_json_bytes(report),
                file_name=f"skill_gap_{stem}.json",
                mime="application/json",
                use_container_width=True,
            )
        else:
            st.info("No dictionary skills detected to populate the table.")

        st.divider()
        t1, t2 = st.columns(2)
        with t1:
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
        with t2:
            st.subheader("Top Job Description TF-IDF Keywords")
            if report.top_jd_keywords:
                st.dataframe(pd.DataFrame(report.top_jd_keywords), use_container_width=True, hide_index=True)

    with tab_map["text"]:
        meta = report.metadata or {}
        st.caption(
            f"**Resume:** `{report.resume_filename}` | **Type:** {meta.get('file_type', 'N/A')} | "
            f"**Pages:** {meta.get('page_count', 1)} | **Resume Words:** {report.resume_word_count} | "
            f"**JD Words:** {report.jd_word_count} | **Dictionary Size:** {meta.get('dictionary_size', 0)} skills"
        )
        i1, i2 = st.columns(2)
        with i1:
            st.markdown("**Normalized Resume Text**")
            st.text_area("Normalized Resume", value=report.resume_cleaned_text, height=230, disabled=True, label_visibility="collapsed")
        with i2:
            st.markdown("**Normalized Job Description Text**")
            st.text_area("Normalized JD", value=report.jd_cleaned_text, height=230, disabled=True, label_visibility="collapsed")

    render_disclaimer(report.disclaimer)


def page_single_analyzer(coverage_weight: float, tfidf_weight: float, history_store: AnalysisHistoryStore) -> None:
    """Page 1: Single Resume vs. Job Description Analyzer."""
    presets = load_sample_presets()
    preset_keys = list(presets.keys())
    preset_param = st.query_params.get("preset", "").lower()
    default_idx = 1 if preset_param == "sample1" else (2 if preset_param == "sample2" else 0)

    selected_preset = st.sidebar.selectbox("Quick Demo Preset:", options=preset_keys, index=default_idx)
    preset_data = presets[selected_preset]
    save_to_history = st.sidebar.checkbox("Save run to SQLite History", value=True)

    default_jd = ""
    default_role = "Target Role"
    if preset_data and preset_data["jd"].exists():
        default_jd = preset_data["jd"].read_text(encoding="utf-8")
        default_role = preset_data["role"]

    in1, in2 = st.columns([1, 1.35])
    with in1:
        st.subheader("1. Resume Input (PDF / DOCX / Text)")
        input_mode = st.radio("Resume Source", ["Upload PDF / DOCX", "Paste Resume Text"], horizontal=True)
        uploaded_file = None
        pasted_resume = ""
        if input_mode == "Upload PDF / DOCX":
            uploaded_file = st.file_uploader(
                "Choose a text-based PDF or DOCX resume",
                type=["pdf", "docx"],
                help="Supports .pdf and .docx up to 10 MB.",
            )
            if preset_data and uploaded_file is None:
                st.info(f"Using preset resume: **{preset_data['resume'].name}** (upload above to override).")
        else:
            pasted_resume = st.text_area(
                "Paste plain-text resume content",
                height=160,
                placeholder="Paste your resume summary, skills, projects, and education...",
            )

    with in2:
        st.subheader("2. Target Job Description")
        job_label = st.text_input("Role Title (optional, for history & PDF export)", value=default_role)
        jd_text = st.text_area(
            "Paste the target job description here",
            value=default_jd,
            height=155,
            placeholder="Paste role responsibilities, required skills, and qualifications...",
        )

    analyze_clicked = st.button("🚀 Analyze Resume & Skill Gaps", type="primary", use_container_width=True)
    should_run = analyze_clicked or (preset_data is not None and uploaded_file is None and input_mode == "Upload PDF / DOCX")

    if should_run:
        pipeline = ResumeAnalysisPipeline(coverage_weight=coverage_weight, tfidf_weight=tfidf_weight)
        try:
            if input_mode == "Paste Resume Text":
                report = pipeline.analyze_raw_text(pasted_resume, jd_text, filename="pasted_resume.txt")
            elif uploaded_file is not None:
                report = pipeline.analyze_uploaded_file(uploaded_file, uploaded_file.name, jd_text)
            elif preset_data is not None:
                report = pipeline.analyze_file_path(preset_data["resume"], jd_text)
            else:
                st.error("Please upload a PDF/DOCX resume, paste resume text, or select a Quick Demo Preset.")
                return

            if analyze_clicked and save_to_history:
                history_store.save_run(report, job_label=job_label)
                st.toast("Saved analysis run to SQLite history!", icon="💾")

            st.divider()
            render_analysis_dashboard(report, job_label=job_label)
        except (DocumentParseError, ValueError) as exc:
            st.error(f"Input Validation / Parsing Error: {exc}")
        except Exception as exc:
            st.error(f"Unexpected error during analysis: {exc}")
    else:
        st.info("Upload a **PDF/DOCX** resume, paste text, or pick a **Quick Demo Preset** in the sidebar to begin.")


def page_batch_comparison(coverage_weight: float, tfidf_weight: float) -> None:
    """Page 2: Compare one resume against multiple target job descriptions."""
    st.subheader("⚖️ Multi-Role Batch Comparison")
    st.caption("Compare a single resume against multiple target job descriptions simultaneously to see which role aligns best.")

    uploaded = st.file_uploader("Upload Resume (PDF or DOCX)", type=["pdf", "docx"], key="batch_resume")
    use_sample = st.checkbox("Use built-in Data Scientist PDF sample if no file uploaded", value=True)

    jd1_default = (SAMPLE_DIR / "sample_jd_data_scientist.txt").read_text(encoding="utf-8") if (SAMPLE_DIR / "sample_jd_data_scientist.txt").exists() else ""
    jd2_default = (SAMPLE_DIR / "sample_jd_ai_intern.txt").read_text(encoding="utf-8") if (SAMPLE_DIR / "sample_jd_ai_intern.txt").exists() else ""

    c1, c2 = st.columns(2)
    with c1:
        r1_name = st.text_input("Role 1 Name", value="Junior Data Scientist")
        r1_jd = st.text_area("Role 1 Job Description", value=jd1_default, height=170)
    with c2:
        r2_name = st.text_input("Role 2 Name", value="AI / ML Engineering Intern")
        r2_jd = st.text_area("Role 2 Job Description", value=jd2_default, height=170)

    r3_name = st.text_input("Role 3 Name (Optional)", value="Python Backend / Data Engineer")
    r3_jd = st.text_area(
        "Role 3 Job Description (Optional)",
        value="Seeking a Python developer skilled in SQL, PostgreSQL, REST API, FastAPI, Docker, Git, Unit Testing, and ETL data pipelines.",
        height=100,
    )

    if st.button("Compare Against All Roles", type="primary", use_container_width=True):
        pipeline = ResumeAnalysisPipeline(coverage_weight=coverage_weight, tfidf_weight=tfidf_weight)
        parser = ResumeParser()
        try:
            if uploaded is not None:
                doc_res = parser.parse_uploaded_file(uploaded, uploaded.name)
            elif use_sample:
                doc_res = parser.parse_file(SAMPLE_DIR / "sample_resume_data_scientist.pdf")
            else:
                st.error("Please upload a PDF or DOCX resume.")
                return

            named_jds = {r1_name: r1_jd, r2_name: r2_jd}
            if r3_name.strip() and r3_jd.strip():
                named_jds[r3_name] = r3_jd

            df = pipeline.compare_resume_against_jds(doc_res, named_jds)
            st.success(f"Compared **{doc_res.filename}** against **{len(df)}** target roles:")
            st.dataframe(df, use_container_width=True, hide_index=True)

            fig = ChartGenerator.batch_comparison_chart(df.to_dict(orient="records"))
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        except DocumentParseError as exc:
            st.error(f"Validation Error: {exc}")


def page_dictionary_manager() -> None:
    """Page 3: Browse, search, and extend the maintainable JSON skill dictionary."""
    st.subheader("📚 Maintainable Skill Dictionary Explorer & Editor")
    extractor = SkillExtractor()
    entries = extractor.get_dictionary_entries()
    df = pd.DataFrame(entries)

    m1, m2 = st.columns(2)
    m1.metric("Total Canonical Skills", str(len(df)))
    m2.metric("Skill Categories", str(df["Category"].nunique() if not df.empty else 0))

    f1, f2 = st.columns([1.2, 1])
    search_q = f1.text_input("Search skills or aliases", placeholder="e.g., Python, sklearn, Docker...")
    cat_filter = f2.multiselect("Filter by Category", options=sorted(df["Category"].unique().tolist()), default=[])

    filtered = df.copy()
    if search_q.strip():
        q = search_q.strip().lower()
        filtered = filtered[
            filtered["Skill"].str.lower().str.contains(q)
            | filtered["Aliases"].str.lower().str.contains(q)
        ]
    if cat_filter:
        filtered = filtered[filtered["Category"].isin(cat_filter)]

    st.dataframe(filtered, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("➕ Add a Custom Skill to `data/skills_dictionary.json`")
    with st.form("add_skill_form", clear_on_submit=True):
        a1, a2 = st.columns(2)
        new_name = a1.text_input("Canonical Skill Name", placeholder="e.g., LangChain")
        existing_cats = extractor.get_categories()
        new_cat = a2.selectbox("Category", options=existing_cats)
        new_aliases = st.text_input("Comma-separated Aliases (optional)", placeholder="e.g., langchain, langgraph")
        new_tip = st.text_input("Actionable Learning Suggestion", placeholder="e.g., Build a RAG pipeline using LangChain.")
        submitted = st.form_submit_button("Save Skill to Dictionary", type="primary")
        if submitted:
            try:
                alias_list = [a.strip() for a in new_aliases.split(",") if a.strip()]
                extractor.add_custom_skill(new_cat, new_name, alias_list, new_tip)
                st.success(f"Added '{new_name}' to category '{new_cat}'!")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


def page_history_tracker(history_store: AnalysisHistoryStore) -> None:
    """Page 4: SQLite-backed Analysis History & Progress Tracker."""
    st.subheader("📈 Analysis History & Progress Tracker (SQLite)")
    df = history_store.fetch_history_df(limit=50)
    if df.empty:
        st.info("No saved runs yet. Run an analysis on the **Single Resume Analyzer** page with 'Save run to SQLite History' checked.")
        return

    h1, h2, h3 = st.columns(3)
    h1.metric("Total Saved Runs", str(len(df)))
    h2.metric("Highest Composite Score", f"{df['Composite (%)'].max():.1f}%")
    h3.metric("Average Keyword Coverage", f"{df['Coverage (%)'].mean():.1f}%")

    fig = ChartGenerator.history_trend_chart(df)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    st.dataframe(df, use_container_width=True, hide_index=True)
    if st.button("🗑️ Clear Saved History"):
        history_store.clear_history()
        st.rerun()


def page_architecture_overview() -> None:
    """Page 5: Built-in System Architecture & Methodology overview for Viva demonstration."""
    st.subheader("🏗️ System Architecture & Methodology (COMP-212L Viva Guide)")
    st.markdown(
        """
        This application follows a **modular Object-Oriented Programming (OOP)** architecture separating frontend presentation (`ui/`, `app.py`) from backend processing (`src/`) and externalized configuration (`data/skills_dictionary.json`, `data/analysis_history.db`).

        | Layer | Module | Key Classes & Responsibility |
        | :--- | :--- | :--- |
        | **Input & Parsing** | `src/document_parser.py` | `ResumeParser` — Extracts text from `.pdf` (`pypdf`) and `.docx` (`python-docx`, paragraphs + tables) with strict validation. |
        | **Preprocessing** | `src/text_preprocessor.py` | `TextPreprocessor` — Unicode NFKC normalization, contact/noise removal, technical symbol preservation (`C++`, `C#`, `Node.js`, `CI/CD`). |
        | **Skill Extraction** | `src/skill_extractor.py` | `SkillExtractor` — Boundary-safe regex matching over `data/skills_dictionary.json` with live custom-skill persistence. |
        | **Matching Engine** | `src/matcher.py` | `ResumeMatcher` — Transparent Keyword Coverage Score + `scikit-learn` TF-IDF Cosine Similarity (1–2 n-grams). |
        | **Gap & Structure** | `src/gap_analyzer.py`, `src/section_analyzer.py` | `SkillGapAnalyzer` & `ResumeSectionAnalyzer` — Missing/underrepresented prioritization + 6-section ATS structure check. |
        | **Persistence & Export** | `src/history_store.py`, `src/report_exporter.py` | `AnalysisHistoryStore` (SQLite) & `ReportExporter` (PDF, JSON, CSV). |
        | **Visualization & UI** | `src/visualizer.py`, `ui/`, `app.py` | `ChartGenerator` (Matplotlib/NumPy) + 5-page modular Streamlit interface. |
        """
    )
    render_disclaimer(
        "Guidance Only: This tool helps job seekers evaluate keyword alignment and identify skill gaps. "
        "Match scores do not guarantee employment outcomes and must not be used for automated hiring decisions."
    )


def main() -> None:
    """Main multi-page Streamlit application router."""
    render_hero_header(
        "COMP-212L: Programming for AI Lab &mdash; PAF-IAST | Full-Framework OOP Python, Scikit-learn, SQLite &amp; Streamlit"
    )

    history_store = AnalysisHistoryStore()

    with st.sidebar:
        st.header("🧭 Navigation")
        page = st.radio(
            "Select Workspace",
            options=[
                "Single Resume Analyzer",
                "Multi-Role Batch Comparison",
                "Skill Dictionary Manager",
                "Analysis History (SQLite)",
                "Architecture & Methodology",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        st.header("⚙️ Scoring Weights")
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
        st.caption(f"Active: **{coverage_pct}%** Coverage + **{100 - coverage_pct}%** TF-IDF")
        st.divider()

    if page == "Single Resume Analyzer":
        page_single_analyzer(coverage_weight, tfidf_weight, history_store)
    elif page == "Multi-Role Batch Comparison":
        page_batch_comparison(coverage_weight, tfidf_weight)
    elif page == "Skill Dictionary Manager":
        page_dictionary_manager()
    elif page == "Analysis History (SQLite)":
        page_history_tracker(history_store)
    else:
        page_architecture_overview()

    with st.sidebar:
        st.divider()
        st.markdown(
            """
            **Project Team (BS AI - Orange)**
            - Muhammad Umar (`B25F0937AI198`)
            - Malak Khalilullah Khan (`B25F2146AI020`)
            - Anees Ahmed (`B25F1833AI025`)
            """
        )


if __name__ == "__main__":
    main()
