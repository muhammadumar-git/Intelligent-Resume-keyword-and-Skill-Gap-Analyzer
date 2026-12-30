"""Feature 2a: Text preprocessing and normalization utilities."""

from __future__ import annotations

import re
import unicodedata
from typing import List


class TextPreprocessor:
    """Cleans and normalizes raw resume and job description text.

    Preserves meaningful technical punctuation such as '+', '#', '.', '-', and '/'
    so skills like C++, C#, Node.js, scikit-learn, and CI/CD remain intact.
    """

    DEFAULT_STOPWORDS = frozenset(
        {
            "a", "an", "the", "and", "or", "but", "if", "in", "on", "at", "to",
            "for", "of", "with", "by", "from", "as", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does", "did",
            "will", "would", "shall", "should", "can", "could", "may", "might",
            "must", "that", "this", "these", "those", "it", "its", "we", "our",
            "you", "your", "they", "their", "he", "she", "his", "her", "who",
            "which", "what", "when", "where", "why", "how", "all", "any", "both",
            "each", "few", "more", "most", "other", "some", "such", "no", "nor",
            "not", "only", "own", "same", "so", "than", "too", "very", "about",
            "into", "over", "after", "before", "between", "under", "through",
            "during", "without", "within", "using", "used", "use", "work",
            "working", "experience", "role", "job", "position", "candidate",
            "team", "company", "responsibilities", "requirements", "required",
            "preferred", "skills", "skill", "strong", "good", "ability", "years",
            "year", "etc", "including", "include", "plus", "looking", "seeking",
        }
    )

    _URL_PATTERN = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
    _EMAIL_PATTERN = re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w+\b")
    _PHONE_PATTERN = re.compile(r"(?:\+?\d[\d\s\-().]{7,}\d)")
    _BULLET_PATTERN = re.compile(r"[\u2022\u2023\u25E6\u2043\u2219•●▪■►◆➤\-–—]+")
    _NOISE_CHARS_PATTERN = re.compile(r"[^a-z0-9\s\+\#\.\-/]")
    _WHITESPACE_PATTERN = re.compile(r"\s+")

    def normalize(self, text: str) -> str:
        """Normalize raw text while keeping technical tokens matchable."""
        if not text:
            return ""

        # Unicode NFKC normalization converts smart quotes, ligatures, etc.
        cleaned = unicodedata.normalize("NFKC", text)
        cleaned = self._URL_PATTERN.sub(" ", cleaned)
        cleaned = self._EMAIL_PATTERN.sub(" ", cleaned)
        cleaned = self._PHONE_PATTERN.sub(" ", cleaned)
        cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
        cleaned = cleaned.lower()

        # Replace bullet symbols and noisy punctuation with spaces while preserving
        # +, #, ., -, / for technical terms (C++, C#, Node.js, CI/CD, scikit-learn).
        cleaned = re.sub(r"[•●▪■►◆➤|()\[\]{}:;,!?\"'`~^*=<>\\]", " ", cleaned)
        cleaned = self._NOISE_CHARS_PATTERN.sub(" ", cleaned)
        cleaned = self._WHITESPACE_PATTERN.sub(" ", cleaned).strip()
        return cleaned

    def tokenize_for_similarity(self, text: str) -> List[str]:
        """Produce stopword-filtered tokens suitable for TF-IDF analysis."""
        normalized = self.normalize(text)
        raw_tokens = normalized.split()
        tokens = []
        for token in raw_tokens:
            stripped = token.strip(".-/")
            if not stripped:
                continue
            if len(stripped) == 1 and stripped not in {"r", "c"}:
                continue
            if stripped in self.DEFAULT_STOPWORDS:
                continue
            if stripped.isdigit():
                continue
            tokens.append(stripped)
        return tokens

    def preprocess_for_tfidf(self, text: str) -> str:
        """Return a clean, stopword-reduced string for TF-IDF vectorization."""
        return " ".join(self.tokenize_for_similarity(text))
