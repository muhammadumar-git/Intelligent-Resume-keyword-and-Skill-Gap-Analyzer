"""Feature 3: Resume-to-job matching using keyword coverage and TF-IDF cosine similarity."""

from __future__ import annotations

from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import MatchMetrics, SkillOccurrence


class ResumeMatcher:
    """Computes transparent match scores between a resume and a job description.

    Combines:
    1. Keyword Coverage Score: percentage of JD skills present in the resume.
    2. TF-IDF Cosine Similarity: text-level similarity using unigrams and bigrams.
    3. Composite Match Score: weighted combination (default 70% coverage / 30% TF-IDF).
    """

    def __init__(
        self, coverage_weight: float = 0.70, tfidf_weight: float = 0.30
    ) -> None:
        if not np.isclose(coverage_weight + tfidf_weight, 1.0):
            raise ValueError("coverage_weight and tfidf_weight must sum to 1.0")
        self.coverage_weight = coverage_weight
        self.tfidf_weight = tfidf_weight

    def compute_metrics(
        self,
        resume_skills: Dict[str, SkillOccurrence],
        jd_skills: Dict[str, SkillOccurrence],
        resume_tfidf_text: str,
        jd_tfidf_text: str,
    ) -> MatchMetrics:
        """Compute matched/missing counts, keyword coverage, and TF-IDF similarity."""
        resume_set = set(resume_skills.keys())
        jd_set = set(jd_skills.keys())

        matched = resume_set.intersection(jd_set)
        missing = jd_set.difference(resume_set)
        extra = resume_set.difference(jd_set)

        total_jd = len(jd_set)
        if total_jd > 0:
            keyword_coverage = (len(matched) / total_jd) * 100.0
        else:
            keyword_coverage = 0.0

        tfidf_sim = self.compute_tfidf_similarity(resume_tfidf_text, jd_tfidf_text)

        if total_jd > 0:
            composite = (
                self.coverage_weight * keyword_coverage
                + self.tfidf_weight * tfidf_sim
            )
        else:
            # If the JD had no dictionary skills, fall back transparently to TF-IDF
            composite = tfidf_sim

        composite = float(np.clip(composite, 0.0, 100.0))

        return MatchMetrics(
            matched_skill_count=len(matched),
            missing_skill_count=len(missing),
            total_jd_skill_count=total_jd,
            extra_resume_skill_count=len(extra),
            keyword_coverage_score=round(keyword_coverage, 1),
            tfidf_cosine_similarity=round(tfidf_sim, 1),
            composite_match_score=round(composite, 1),
            coverage_weight=self.coverage_weight,
            tfidf_weight=self.tfidf_weight,
            match_band=self._classify_band(composite),
        )

    @staticmethod
    def compute_tfidf_similarity(resume_text: str, jd_text: str) -> float:
        """Calculate TF-IDF cosine similarity scaled to 0-100%."""
        if not resume_text.strip() or not jd_text.strip():
            return 0.0

        try:
            vectorizer = TfidfVectorizer(
                ngram_range=(1, 2),
                sublinear_tf=True,
                token_pattern=r"(?u)\b[a-zA-Z0-9\+\#\.\-]{2,}\b",
            )
            tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
            similarity = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0, 0])
            return float(np.clip(similarity * 100.0, 0.0, 100.0))
        except ValueError:
            # Empty vocabulary (e.g., all words filtered out)
            return 0.0

    @staticmethod
    def extract_top_jd_keywords(
        jd_tfidf_text: str, resume_tfidf_text: str, top_n: int = 12
    ) -> List[Dict[str, object]]:
        """Identify the highest-weighted TF-IDF terms in the job description."""
        if not jd_tfidf_text.strip():
            return []

        try:
            vectorizer = TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=200,
                token_pattern=r"(?u)\b[a-zA-Z0-9\+\#\.\-]{2,}\b",
            )
            matrix = vectorizer.fit_transform([jd_tfidf_text, resume_tfidf_text or ""])
            feature_names = vectorizer.get_feature_names_out()
            jd_weights = matrix[0].toarray().ravel()
            resume_weights = matrix[1].toarray().ravel()

            top_indices = np.argsort(jd_weights)[::-1][:top_n]
            keywords = []
            for idx in top_indices:
                weight = float(jd_weights[idx])
                if weight <= 0:
                    continue
                keywords.append(
                    {
                        "Keyword": str(feature_names[idx]),
                        "JD TF-IDF Weight": round(weight, 4),
                        "In Resume": "Yes" if resume_weights[idx] > 0 else "No",
                    }
                )
            return keywords
        except ValueError:
            return []

    @staticmethod
    def _classify_band(score: float) -> str:
        """Convert numeric composite score into a clear qualitative band."""
        if score >= 80.0:
            return "Strong Match"
        if score >= 60.0:
            return "Good Match"
        if score >= 40.0:
            return "Moderate Match"
        return "Low Match"
