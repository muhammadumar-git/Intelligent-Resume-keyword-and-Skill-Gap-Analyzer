"""Automated unit and integration tests covering all 5 proposed features and edge cases."""

from __future__ import annotations

from pathlib import Path
import pytest

from src import (
    ChartGenerator,
    DocumentParseError,
    ResumeAnalysisPipeline,
    ResumeMatcher,
    ResumeParser,
    SkillExtractor,
    TextPreprocessor,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DIR = PROJECT_ROOT / "sample_data"


class TestFeature1DocumentParsing:
    """Tests for PDF/DOCX parsing and input validation."""

    def setup_method(self) -> None:
        self.parser = ResumeParser()

    def test_parse_valid_pdf(self) -> None:
        res = self.parser.parse_file(SAMPLE_DIR / "sample_resume_data_scientist.pdf")
        assert res.file_type == "PDF"
        assert res.word_count > 50
        assert "Python" in res.raw_text

    def test_parse_valid_docx(self) -> None:
        res = self.parser.parse_file(SAMPLE_DIR / "sample_resume_ml_engineer.docx")
        assert res.file_type == "DOCX"
        assert res.word_count > 40
        assert "PyTorch" in res.raw_text

    def test_reject_unsupported_extension(self) -> None:
        with pytest.raises(DocumentParseError, match="Unsupported file format"):
            self.parser.parse_bytes(b"hello world", filename="resume.txt")

    def test_reject_empty_bytes(self) -> None:
        with pytest.raises(DocumentParseError, match="empty"):
            self.parser.parse_bytes(b"", filename="resume.pdf")

    def test_reject_empty_text_pdf(self) -> None:
        with pytest.raises(DocumentParseError, match="No selectable text"):
            self.parser.parse_file(SAMPLE_DIR / "sample_resume_empty.pdf")

    def test_reject_corrupted_pdf(self) -> None:
        with pytest.raises(DocumentParseError, match="Could not read PDF"):
            self.parser.parse_bytes(b"not-a-real-pdf-header", filename="broken.pdf")

    def test_validate_empty_and_short_jd(self) -> None:
        with pytest.raises(DocumentParseError, match="cannot be empty"):
            self.parser.validate_job_description("   ")
        with pytest.raises(DocumentParseError, match="insufficient text"):
            self.parser.validate_job_description("Python SQL")
        _, warnings = self.parser.validate_job_description("Python SQL Pandas Matplotlib")
        assert len(warnings) == 1


class TestFeature2PreprocessingAndExtraction:
    """Tests for text normalization and boundary-safe skill extraction."""

    def setup_method(self) -> None:
        self.preprocessor = TextPreprocessor()
        self.extractor = SkillExtractor()

    def test_normalization_preserves_technical_tokens(self) -> None:
        raw = "Contact: test@example.com | https://site.com • Skills: C++, C#, Node.js, CI/CD & scikit-learn!"
        norm = self.preprocessor.normalize(raw)
        assert "test@example.com" not in norm
        assert "https://site.com" not in norm
        assert "c++" in norm
        assert "c#" in norm
        assert "node.js" in norm
        assert "ci/cd" in norm

    def test_skill_extraction_aliases_and_boundaries(self) -> None:
        text = self.preprocessor.normalize(
            "Experienced in Python3, sklearn, NLP, C++, and SQL. Not just programming or artistic."
        )
        skills = self.extractor.extract(text)
        assert "Python" in skills
        assert "Scikit-learn" in skills
        assert "Natural Language Processing" in skills
        assert "C++" in skills
        assert "SQL" in skills
        # 'R' must NOT falsely match inside 'programming' or 'artistic'
        assert "R" not in skills
        # 'TF-IDF' must NOT falsely trigger 'TensorFlow'
        tfidf_skills = self.extractor.extract(
            self.preprocessor.normalize("Built a TF-IDF and Cosine Similarity ranker.")
        )
        assert "TF-IDF" in tfidf_skills
        assert "TensorFlow" not in tfidf_skills


class TestFeature3MatchingAndScoring:
    """Tests for keyword coverage score and TF-IDF cosine similarity."""

    def test_exact_match_scores_high(self) -> None:
        pipeline = ResumeAnalysisPipeline()
        text = (
            "Python SQL Machine Learning Pandas NumPy Scikit-learn Matplotlib Git Docker "
            "Data Analysis Statistics Streamlit"
        )
        report = pipeline.analyze_raw_text(text, text)
        assert report.metrics.keyword_coverage_score == 100.0
        assert report.metrics.tfidf_cosine_similarity == 100.0
        assert report.metrics.composite_match_score == 100.0
        assert report.metrics.match_band == "Strong Match"

    def test_partial_match_and_missing_skills(self) -> None:
        pipeline = ResumeAnalysisPipeline()
        resume = (
            "Built Python and Pandas scripts for Data Analysis and Matplotlib visualization "
            "with Git version control."
        )
        jd = (
            "Looking for Python, Pandas, Docker, AWS, Kubernetes, Power BI, and SQL skills. "
            "Docker and AWS experience is essential for deployment."
        )
        report = pipeline.analyze_raw_text(resume, jd)
        matched_names = {item.skill for item in report.matched_skills}
        missing_names = {item.skill for item in report.missing_skills}
        assert "Python" in matched_names
        assert "Pandas" in matched_names
        assert "Docker" in missing_names
        assert "AWS" in missing_names
        assert "SQL" in missing_names
        assert 0.0 < report.metrics.keyword_coverage_score < 100.0
        assert 0.0 < report.metrics.tfidf_cosine_similarity < 100.0

    def test_invalid_weights_raise_error(self) -> None:
        with pytest.raises(ValueError):
            ResumeMatcher(coverage_weight=0.8, tfidf_weight=0.5)


class TestFeature4And5GapReportAndCharts:
    """End-to-end integration tests for gap analysis, suggestions, DataFrame export, and charts."""

    def test_end_to_end_pdf_pipeline(self) -> None:
        pipeline = ResumeAnalysisPipeline()
        jd_text = (SAMPLE_DIR / "sample_jd_data_scientist.txt").read_text(encoding="utf-8")
        report = pipeline.analyze_file_path(
            SAMPLE_DIR / "sample_resume_data_scientist.pdf", jd_text
        )

        assert report.metrics.matched_skill_count > 5
        assert report.metrics.missing_skill_count > 0
        assert len(report.actionable_suggestions) >= 1
        assert len(report.category_summaries) >= 3
        assert "Guidance Only" in report.disclaimer

        df = ResumeAnalysisPipeline.report_to_dataframe(report)
        assert not df.empty
        assert {"Skill", "Category", "Status", "Priority"}.issubset(df.columns)

        # Verify all 4 Matplotlib charts generate cleanly without error
        for fig in [
            ChartGenerator.score_breakdown_chart(report),
            ChartGenerator.skill_distribution_chart(report),
            ChartGenerator.category_coverage_chart(report.category_summaries),
            ChartGenerator.skill_frequency_comparison_chart(
                report.matched_skills, report.missing_skills
            ),
        ]:
            assert fig is not None
            fig.clf()

    def test_end_to_end_docx_pipeline(self) -> None:
        pipeline = ResumeAnalysisPipeline()
        jd_text = (SAMPLE_DIR / "sample_jd_ai_intern.txt").read_text(encoding="utf-8")
        report = pipeline.analyze_file_path(
            SAMPLE_DIR / "sample_resume_ml_engineer.docx", jd_text
        )
        assert report.metrics.composite_match_score > 40.0
        assert len(report.matched_skills) > 0
        assert len(report.missing_skills) > 0
