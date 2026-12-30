"""End-to-end OOP orchestrator connecting parsing, extraction, matching, and gap analysis."""

from __future__ import annotations

from pathlib import Path
from typing import BinaryIO, Optional, Union

import pandas as pd

from .document_parser import ResumeParser
from .gap_analyzer import SkillGapAnalyzer
from .matcher import ResumeMatcher
from .models import AnalysisReport, DocumentExtractionResult
from .section_analyzer import ResumeSectionAnalyzer
from .skill_extractor import SkillExtractor
from .text_preprocessor import TextPreprocessor


class ResumeAnalysisPipeline:
    """High-level facade coordinating all stages of resume-to-JD analysis."""

    def __init__(
        self,
        dictionary_path: Optional[Union[str, Path]] = None,
        coverage_weight: float = 0.70,
        tfidf_weight: float = 0.30,
    ) -> None:
        self.parser = ResumeParser()
        self.preprocessor = TextPreprocessor()
        self.extractor = SkillExtractor(
            dictionary_path=dictionary_path, preprocessor=self.preprocessor
        )
        self.matcher = ResumeMatcher(
            coverage_weight=coverage_weight, tfidf_weight=tfidf_weight
        )
        self.gap_analyzer = SkillGapAnalyzer()
        self.section_analyzer = ResumeSectionAnalyzer()

    def analyze_uploaded_file(
        self, file_obj: BinaryIO, filename: str, job_description: str
    ) -> AnalysisReport:
        """Run full pipeline from an uploaded file stream and JD string."""
        doc_result = self.parser.parse_uploaded_file(file_obj, filename)
        return self._run_core_analysis(doc_result, job_description)

    def analyze_file_path(
        self, file_path: Union[str, Path], job_description: str
    ) -> AnalysisReport:
        """Run full pipeline from a local PDF/DOCX file path and JD string."""
        doc_result = self.parser.parse_file(file_path)
        return self._run_core_analysis(doc_result, job_description)

    def analyze_raw_text(
        self,
        resume_text: str,
        job_description: str,
        filename: str = "pasted_resume.txt",
    ) -> AnalysisReport:
        """Run full pipeline directly on raw text (useful for testing and quick demos)."""
        if not resume_text or not resume_text.strip():
            raise ValueError("Resume text cannot be empty.")
        words = resume_text.strip().split()
        warnings = []
        if len(words) < ResumeParser.MIN_MEANINGFUL_WORDS:
            warnings.append(
                f"Resume text is very short ({len(words)} words). Results may be limited."
            )
        doc_result = DocumentExtractionResult(
            filename=filename,
            file_type="TEXT",
            raw_text=resume_text,
            page_count=1,
            char_count=len(resume_text.strip()),
            word_count=len(words),
            warnings=warnings,
        )
        return self._run_core_analysis(doc_result, job_description)

    def _run_core_analysis(
        self, doc_result: DocumentExtractionResult, job_description: str
    ) -> AnalysisReport:
        """Execute preprocessing, extraction, scoring, and gap reporting."""
        validated_jd, jd_warnings = self.parser.validate_job_description(job_description)
        all_warnings = list(doc_result.warnings) + jd_warnings

        resume_normalized = self.preprocessor.normalize(doc_result.raw_text)
        jd_normalized = self.preprocessor.normalize(validated_jd)

        resume_tfidf_text = self.preprocessor.preprocess_for_tfidf(doc_result.raw_text)
        jd_tfidf_text = self.preprocessor.preprocess_for_tfidf(validated_jd)

        resume_skills = self.extractor.extract(resume_normalized)
        jd_skills = self.extractor.extract(jd_normalized)

        if not jd_skills:
            all_warnings.append(
                "No skills from the skill dictionary were matched in the job description. "
                "The composite score has fallen back to TF-IDF cosine similarity."
            )
        if not resume_skills:
            all_warnings.append(
                "No skills from the skill dictionary were detected in the resume. "
                "Check that the resume contains explicit skill keywords."
            )

        metrics = self.matcher.compute_metrics(
            resume_skills=resume_skills,
            jd_skills=jd_skills,
            resume_tfidf_text=resume_tfidf_text,
            jd_tfidf_text=jd_tfidf_text,
        )
        top_keywords = self.matcher.extract_top_jd_keywords(
            jd_tfidf_text=jd_tfidf_text, resume_tfidf_text=resume_tfidf_text
        )

        (
            matched_items,
            missing_items,
            underrepresented_items,
            additional_items,
            category_summaries,
            suggestions,
        ) = self.gap_analyzer.analyze(resume_skills, jd_skills)

        section_check = self.section_analyzer.analyze(doc_result.raw_text)

        return AnalysisReport(
            resume_filename=doc_result.filename,
            resume_word_count=doc_result.word_count,
            jd_word_count=len(validated_jd.split()),
            resume_cleaned_text=resume_normalized,
            jd_cleaned_text=jd_normalized,
            metrics=metrics,
            matched_skills=matched_items,
            missing_skills=missing_items,
            underrepresented_skills=underrepresented_items,
            additional_resume_skills=additional_items,
            category_summaries=category_summaries,
            top_jd_keywords=top_keywords,
            actionable_suggestions=suggestions,
            warnings=all_warnings,
            section_check=section_check,
            metadata={
                "file_type": doc_result.file_type,
                "page_count": doc_result.page_count,
                "dictionary_size": self.extractor.total_dictionary_skills,
            },
        )

    def compare_resume_against_jds(
        self,
        doc_result: DocumentExtractionResult,
        named_jds: dict[str, str],
    ) -> pd.DataFrame:
        """Compare a single parsed resume against multiple named job descriptions."""
        rows = []
        for role_name, jd_text in named_jds.items():
            if not jd_text or not jd_text.strip():
                continue
            report = self._run_core_analysis(doc_result, jd_text)
            m = report.metrics
            top_missing = ", ".join(x.skill for x in report.missing_skills[:5]) or "None"
            rows.append(
                {
                    "Target Role": role_name,
                    "Composite (%)": m.composite_match_score,
                    "Coverage (%)": m.keyword_coverage_score,
                    "TF-IDF (%)": m.tfidf_cosine_similarity,
                    "Matched / JD": f"{m.matched_skill_count} / {m.total_jd_skill_count}",
                    "Match Band": m.match_band,
                    "Top Missing Skills": top_missing,
                }
            )
        df = pd.DataFrame(rows)
        if not df.empty:
            df = df.sort_values("Composite (%)", ascending=False).reset_index(drop=True)
        return df

    @staticmethod
    def report_to_dataframe(report: AnalysisReport) -> pd.DataFrame:
        """Convert matched and missing skill items into a Pandas DataFrame for display/export."""
        rows = []
        for item in report.missing_skills + report.matched_skills:
            rows.append(
                {
                    "Skill": item.skill,
                    "Category": item.category,
                    "Status": item.status,
                    "Priority": item.priority,
                    "JD Mentions": item.jd_frequency,
                    "Resume Mentions": item.resume_frequency,
                    "Guidance": item.recommendation,
                }
            )
        return pd.DataFrame(rows)
