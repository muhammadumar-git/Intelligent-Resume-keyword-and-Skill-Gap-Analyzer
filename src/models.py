"""Domain data models for the Intelligent Resume Keyword & Skill Gap Analyzer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class DocumentExtractionResult:
    """Represents the output of parsing a resume file."""

    filename: str
    file_type: str
    raw_text: str
    page_count: int = 1
    char_count: int = 0
    word_count: int = 0
    warnings: List[str] = field(default_factory=list)


@dataclass
class SkillOccurrence:
    """Represents a single extracted skill and its frequency in a document."""

    canonical_name: str
    category: str
    count: int
    matched_terms: List[str] = field(default_factory=list)
    suggestion: str = ""


@dataclass
class MatchMetrics:
    """Transparent scoring metrics comparing a resume against a job description."""

    matched_skill_count: int
    missing_skill_count: int
    total_jd_skill_count: int
    extra_resume_skill_count: int
    keyword_coverage_score: float  # 0.0 to 100.0
    tfidf_cosine_similarity: float  # 0.0 to 100.0
    composite_match_score: float  # Weighted combination (0.0 to 100.0)
    coverage_weight: float = 0.70
    tfidf_weight: float = 0.30
    match_band: str = "Moderate"


@dataclass
class SkillGapItem:
    """Details a matched, missing, or underrepresented skill with guidance."""

    skill: str
    category: str
    status: str  # "Matched", "Missing", "Underrepresented", "Additional"
    jd_frequency: int
    resume_frequency: int
    priority: str  # "High", "Medium", "Low"
    recommendation: str


@dataclass
class CategorySummary:
    """Aggregated skill coverage statistics for a single skill category."""

    category: str
    jd_skills: int
    matched_skills: int
    missing_skills: int
    coverage_percent: float


@dataclass
class AnalysisReport:
    """Complete structured output produced by ResumeAnalysisPipeline."""

    resume_filename: str
    resume_word_count: int
    jd_word_count: int
    resume_cleaned_text: str
    jd_cleaned_text: str
    metrics: MatchMetrics
    matched_skills: List[SkillGapItem]
    missing_skills: List[SkillGapItem]
    underrepresented_skills: List[SkillGapItem]
    additional_resume_skills: List[SkillGapItem]
    category_summaries: List[CategorySummary]
    top_jd_keywords: List[Dict[str, object]]
    actionable_suggestions: List[str]
    warnings: List[str] = field(default_factory=list)
    disclaimer: str = (
        "Guidance Only: This analysis is intended to help job seekers identify "
        "potential keyword and skill gaps. Match scores do not guarantee "
        "employment outcomes and should not be used for automated hiring decisions."
    )
    section_check: Optional[object] = None
    metadata: Optional[Dict[str, object]] = None
