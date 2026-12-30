"""Feature 4: Skill-gap analysis and actionable recommendation engine."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Tuple

from .models import CategorySummary, SkillGapItem, SkillOccurrence


class SkillGapAnalyzer:
    """Produces matched, missing, underrepresented, and category-level skill reports."""

    def analyze(
        self,
        resume_skills: Dict[str, SkillOccurrence],
        jd_skills: Dict[str, SkillOccurrence],
    ) -> Tuple[
        List[SkillGapItem],
        List[SkillGapItem],
        List[SkillGapItem],
        List[SkillGapItem],
        List[CategorySummary],
        List[str],
    ]:
        """Compare extracted resume and JD skills to build the skill-gap report."""
        matched_items: List[SkillGapItem] = []
        missing_items: List[SkillGapItem] = []
        underrepresented_items: List[SkillGapItem] = []
        additional_items: List[SkillGapItem] = []

        # Analyze all skills required/mentioned in the job description
        for skill_name, jd_occ in sorted(
            jd_skills.items(), key=lambda kv: (-kv[1].count, kv[0])
        ):
            res_occ = resume_skills.get(skill_name)
            if res_occ is not None:
                is_underrepresented = jd_occ.count >= 2 and res_occ.count == 1
                priority = "Medium" if is_underrepresented else "Low"
                rec = (
                    f"Emphasized {jd_occ.count} times in the job description but mentioned "
                    f"only once in your resume. Consider adding a concrete project bullet "
                    f"demonstrating {skill_name}."
                    if is_underrepresented
                    else f"Present in your resume ({res_occ.count} mention(s)). Keep highlighting measurable results."
                )
                item = SkillGapItem(
                    skill=skill_name,
                    category=jd_occ.category,
                    status="Underrepresented" if is_underrepresented else "Matched",
                    jd_frequency=jd_occ.count,
                    resume_frequency=res_occ.count,
                    priority=priority,
                    recommendation=rec,
                )
                matched_items.append(item)
                if is_underrepresented:
                    underrepresented_items.append(item)
            else:
                priority = "High" if jd_occ.count >= 2 else "Medium"
                missing_items.append(
                    SkillGapItem(
                        skill=skill_name,
                        category=jd_occ.category,
                        status="Missing",
                        jd_frequency=jd_occ.count,
                        resume_frequency=0,
                        priority=priority,
                        recommendation=jd_occ.suggestion,
                    )
                )

        # Additional skills present in resume that were not in the JD
        for skill_name, res_occ in sorted(resume_skills.items()):
            if skill_name not in jd_skills:
                additional_items.append(
                    SkillGapItem(
                        skill=skill_name,
                        category=res_occ.category,
                        status="Additional",
                        jd_frequency=0,
                        resume_frequency=res_occ.count,
                        priority="Low",
                        recommendation=(
                            f"Bonus skill not explicitly requested in this JD "
                            f"({res_occ.count} mention(s) in resume)."
                        ),
                    )
                )

        # Category-level coverage breakdown
        cat_jd: Dict[str, int] = defaultdict(int)
        cat_matched: Dict[str, int] = defaultdict(int)
        for skill_name, jd_occ in jd_skills.items():
            cat_jd[jd_occ.category] += 1
            if skill_name in resume_skills:
                cat_matched[jd_occ.category] += 1

        category_summaries: List[CategorySummary] = []
        for category, total in sorted(cat_jd.items(), key=lambda kv: (-kv[1], kv[0])):
            m_count = cat_matched[category]
            miss_count = total - m_count
            cov = round((m_count / total) * 100.0, 1) if total > 0 else 0.0
            category_summaries.append(
                CategorySummary(
                    category=category,
                    jd_skills=total,
                    matched_skills=m_count,
                    missing_skills=miss_count,
                    coverage_percent=cov,
                )
            )

        suggestions = self._build_actionable_suggestions(
            missing_items, underrepresented_items, category_summaries, matched_items
        )

        return (
            matched_items,
            missing_items,
            underrepresented_items,
            additional_items,
            category_summaries,
            suggestions,
        )

    @staticmethod
    def _build_actionable_suggestions(
        missing: List[SkillGapItem],
        underrepresented: List[SkillGapItem],
        categories: List[CategorySummary],
        matched: List[SkillGapItem],
    ) -> List[str]:
        """Generate concise, honest, practical guidance for the job seeker."""
        suggestions: List[str] = []

        high_priority_missing = [m for m in missing if m.priority == "High"]
        if high_priority_missing:
            names = ", ".join(m.skill for m in high_priority_missing[:5])
            suggestions.append(
                f"Prioritize high-frequency missing skills: {names}. "
                "If you already have hands-on experience with any of these, add them accurately to your Skills and Projects sections; otherwise, consider building a small portfolio project."
            )

        medium_missing = [m for m in missing if m.priority == "Medium"]
        if medium_missing:
            names = ", ".join(m.skill for m in medium_missing[:5])
            suggestions.append(
                f"Address secondary skill gaps: {names}. "
                "Review whether equivalent tools or coursework can be highlighted using standard industry terminology."
            )

        if underrepresented:
            names = ", ".join(u.skill for u in underrepresented[:4])
            suggestions.append(
                f"Strengthen underrepresented skills ({names}): these appear multiple times in the job description "
                "but only once in your resume. Add context showing how you applied them."
            )

        weak_categories = [c for c in categories if c.coverage_percent < 50.0]
        if weak_categories:
            cat_list = ", ".join(
                f"{c.category} ({c.coverage_percent:.0f}%)" for c in weak_categories[:3]
            )
            suggestions.append(
                f"Lowest coverage areas: {cat_list}. Focusing your learning or resume tailoring here will yield the largest coverage improvement."
            )

        if not missing and matched:
            suggestions.append(
                "Your resume already covers all dictionary skills detected in this job description. "
                "Focus on quantifying project outcomes and aligning summary phrasing with the role."
            )

        if not suggestions:
            suggestions.append(
                "No specific technical skills from the dictionary were detected in the job description. "
                "Verify that the full requirements section was pasted and review the TF-IDF keyword table."
            )

        return suggestions
