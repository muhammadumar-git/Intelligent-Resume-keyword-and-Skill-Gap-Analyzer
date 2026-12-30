"""Feature 2b: Dictionary-driven rule-based skill extraction."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .models import SkillOccurrence
from .text_preprocessor import TextPreprocessor


class SkillExtractor:
    """Identifies skills and keywords using a maintainable JSON skill dictionary.

    Uses boundary-safe regex matching so short or symbolic terms (e.g., 'R',
    'C++', 'C#', 'SQL', 'AI', 'Node.js') do not trigger false substring matches.
    """

    def __init__(
        self,
        dictionary_path: Optional[UnionPath] = None,
        preprocessor: Optional[TextPreprocessor] = None,
    ) -> None:
        self.preprocessor = preprocessor or TextPreprocessor()
        if dictionary_path is None:
            dictionary_path = (
                Path(__file__).resolve().parent.parent / "data" / "skills_dictionary.json"
            )
        self.dictionary_path = Path(dictionary_path)
        self._compiled_skills: List[
            Tuple[str, str, str, List[Tuple[str, re.Pattern[str]]]]
        ] = []
        self._load_dictionary()

    def _load_dictionary(self) -> None:
        """Load and pre-compile regex patterns for every skill and alias."""
        if not self.dictionary_path.exists():
            raise FileNotFoundError(
                f"Skill dictionary not found at: {self.dictionary_path}"
            )

        with self.dictionary_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

        categories = data.get("categories", {})
        compiled = []
        for category, items in categories.items():
            for item in items:
                canonical = item["name"].strip()
                suggestion = item.get(
                    "suggestion",
                    f"Consider building practical experience with {canonical} and highlighting it on your resume.",
                )
                terms = [canonical] + list(item.get("aliases", []))
                # Deduplicate while preserving order, normalized to lowercase
                unique_terms = []
                seen = set()
                for t in terms:
                    norm_t = self.preprocessor.normalize(t)
                    if norm_t and norm_t not in seen:
                        seen.add(norm_t)
                        unique_terms.append(norm_t)

                # Sort longest first so multi-word phrases are matched cleanly
                unique_terms.sort(key=len, reverse=True)
                patterns = [
                    (term, self._build_boundary_pattern(term)) for term in unique_terms
                ]
                compiled.append((canonical, category, suggestion, patterns))

        self._compiled_skills = compiled

    @staticmethod
    def _build_boundary_pattern(term: str) -> re.Pattern[str]:
        """Build a boundary-safe regex pattern that respects symbols like + and #."""
        escaped = re.escape(term)
        # Allow flexible whitespace inside multi-word terms
        escaped = escaped.replace(r"\ ", r"\s+")
        pattern = rf"(?<![a-z0-9\+\#\-]){escaped}(?![a-z0-9\+\#\-])"
        return re.compile(pattern, re.IGNORECASE)

    @property
    def total_dictionary_skills(self) -> int:
        """Total number of canonical skills loaded in the dictionary."""
        return len(self._compiled_skills)

    def get_categories(self) -> List[str]:
        """Return unique skill categories in dictionary order."""
        seen = []
        for _, category, _, _ in self._compiled_skills:
            if category not in seen:
                seen.append(category)
        return seen

    def extract(self, normalized_text: str) -> Dict[str, SkillOccurrence]:
        """Extract all matching skills and their occurrence counts from text."""
        if not normalized_text:
            return {}

        results: Dict[str, SkillOccurrence] = {}
        for canonical, category, suggestion, patterns in self._compiled_skills:
            total_count = 0
            matched_terms: List[str] = []
            # Track character spans to avoid double-counting overlapping aliases
            occupied_spans: List[Tuple[int, int]] = []

            for term, regex in patterns:
                for match in regex.finditer(normalized_text):
                    start, end = match.span()
                    if any(
                        not (end <= o_start or start >= o_end)
                        for o_start, o_end in occupied_spans
                    ):
                        continue
                    occupied_spans.append((start, end))
                    total_count += 1
                    if term not in matched_terms:
                        matched_terms.append(term)

            if total_count > 0:
                results[canonical] = SkillOccurrence(
                    canonical_name=canonical,
                    category=category,
                    count=total_count,
                    matched_terms=matched_terms,
                    suggestion=suggestion,
                )

        return results

    def get_dictionary_entries(self) -> List[Dict[str, str]]:
        """Return all dictionary skills as flat records for UI browsing/searching."""
        with self.dictionary_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        rows: List[Dict[str, str]] = []
        for category, items in data.get("categories", {}).items():
            for item in items:
                rows.append(
                    {
                        "Skill": item["name"],
                        "Category": category,
                        "Aliases": ", ".join(item.get("aliases", [])),
                        "Suggestion": item.get("suggestion", ""),
                    }
                )
        return rows

    def add_custom_skill(
        self,
        category: str,
        name: str,
        aliases: Optional[List[str]] = None,
        suggestion: str = "",
    ) -> None:
        """Persist a new canonical skill into the JSON dictionary and reload patterns."""
        clean_name = name.strip()
        clean_cat = category.strip()
        if not clean_name or not clean_cat:
            raise ValueError("Skill name and category are required.")

        with self.dictionary_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

        categories = data.setdefault("categories", {})
        cat_items = categories.setdefault(clean_cat, [])
        existing_lower = {
            item["name"].strip().lower()
            for items in categories.values()
            for item in items
        }
        if clean_name.lower() in existing_lower:
            raise ValueError(f"Skill '{clean_name}' already exists in the dictionary.")

        clean_aliases = [a.strip() for a in (aliases or []) if a.strip()]
        cat_items.append(
            {
                "name": clean_name,
                "aliases": clean_aliases,
                "suggestion": suggestion.strip()
                or f"Build practical experience with {clean_name} and highlight it in your projects.",
            }
        )
        with self.dictionary_path.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        self._load_dictionary()


UnionPath = Path | str
