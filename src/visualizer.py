"""Feature 5 helper: Matplotlib chart builders for the Streamlit dashboard."""

from __future__ import annotations

from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .models import AnalysisReport, CategorySummary, SkillGapItem


class ChartGenerator:
    """Generates clean, publication-ready Matplotlib charts for the analysis dashboard."""

    PRIMARY = "#1B365D"
    SECONDARY = "#2E86AB"
    SUCCESS = "#2A9D8F"
    DANGER = "#E76F51"
    WARNING = "#E9C46A"
    NEUTRAL = "#6C757D"

    @classmethod
    def score_breakdown_chart(cls, report: AnalysisReport) -> plt.Figure:
        """Horizontal bar chart comparing Keyword Coverage, TF-IDF Similarity, and Composite Score."""
        metrics = report.metrics
        labels = [
            "Composite Match Score",
            "Keyword Coverage Score",
            "TF-IDF Cosine Similarity",
        ]
        values = [
            metrics.composite_match_score,
            metrics.keyword_coverage_score,
            metrics.tfidf_cosine_similarity,
        ]
        colors = [cls.PRIMARY, cls.SUCCESS, cls.SECONDARY]

        fig, ax = plt.subplots(figsize=(6.4, 3.2), dpi=130)
        y_pos = np.arange(len(labels))
        bars = ax.barh(y_pos, values, color=colors, height=0.55, edgecolor="none")

        ax.set_yticks(y_pos)
        ax.set_yticklabels(labels, fontsize=9.5, fontweight="bold", color="#222222")
        ax.invert_yaxis()
        ax.set_xlim(0, 112)
        ax.set_xlabel("Score (%)", fontsize=9.5, color="#333333")
        ax.set_title("Transparent Match Score Breakdown", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=10)
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        for bar, val in zip(bars, values):
            ax.text(
                min(val + 2.0, 102.0),
                bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%",
                va="center",
                ha="left",
                fontsize=9.5,
                fontweight="bold",
                color=cls.PRIMARY,
            )

        fig.tight_layout()
        return fig

    @classmethod
    def skill_distribution_chart(cls, report: AnalysisReport) -> plt.Figure:
        """Donut chart showing Matched vs. Missing JD skills."""
        matched = report.metrics.matched_skill_count
        missing = report.metrics.missing_skill_count

        fig, ax = plt.subplots(figsize=(4.6, 3.2), dpi=130)
        if matched + missing == 0:
            ax.text(0.5, 0.5, "No JD skills detected", ha="center", va="center", fontsize=10, color=cls.NEUTRAL)
            ax.axis("off")
            return fig

        sizes = [matched, missing]
        labels = [f"Matched ({matched})", f"Missing ({missing})"]
        colors = [cls.SUCCESS, cls.DANGER]

        _, _, autotexts = ax.pie(
            sizes,
            labels=labels,
            colors=colors,
            autopct="%1.0f%%",
            startangle=90,
            pctdistance=0.75,
            wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2},
            textprops={"fontsize": 9, "color": "#222222"},
        )
        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontweight("bold")

        ax.text(
            0,
            0,
            f"{report.metrics.keyword_coverage_score:.0f}%\nCoverage",
            ha="center",
            va="center",
            fontsize=11,
            fontweight="bold",
            color=cls.PRIMARY,
        )
        ax.set_title("JD Skill Match Ratio", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=8)
        fig.tight_layout()
        return fig

    @classmethod
    def category_coverage_chart(cls, summaries: List[CategorySummary]) -> plt.Figure:
        """Stacked horizontal bar chart of matched vs. missing skills per category."""
        fig, ax = plt.subplots(figsize=(6.8, max(3.0, 0.55 * len(summaries) + 1.2)), dpi=130)
        if not summaries:
            ax.text(0.5, 0.5, "No categorized JD skills to display", ha="center", va="center", fontsize=10, color=cls.NEUTRAL)
            ax.axis("off")
            return fig

        categories = [s.category for s in summaries]
        matched = np.array([s.matched_skills for s in summaries])
        missing = np.array([s.missing_skills for s in summaries])
        y_pos = np.arange(len(categories))

        ax.barh(y_pos, matched, color=cls.SUCCESS, height=0.58, label="Matched")
        ax.barh(y_pos, missing, left=matched, color=cls.DANGER, height=0.58, label="Missing")

        ax.set_yticks(y_pos)
        ax.set_yticklabels(categories, fontsize=9, color="#222222")
        ax.invert_yaxis()
        ax.set_xlabel("Number of Skills in Job Description", fontsize=9.5, color="#333333")
        ax.set_title("Skill Coverage by Category", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=10)
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(loc="lower right", frameon=True, fontsize=8.5)

        max_total = int(np.max(matched + missing)) if len(matched) else 1
        ax.set_xlim(0, max_total + 1.5)
        for idx, s in enumerate(summaries):
            ax.text(
                s.jd_skills + 0.15,
                idx,
                f"{s.coverage_percent:.0f}%",
                va="center",
                ha="left",
                fontsize=8.5,
                fontweight="bold",
                color=cls.PRIMARY,
            )

        fig.tight_layout()
        return fig

    @classmethod
    def skill_frequency_comparison_chart(
        cls, matched: List[SkillGapItem], missing: List[SkillGapItem], top_n: int = 10
    ) -> plt.Figure:
        """Grouped bar chart comparing JD vs. Resume mention counts for top JD skills."""
        combined = sorted(
            matched + missing, key=lambda x: (-x.jd_frequency, x.skill)
        )[:top_n]

        fig, ax = plt.subplots(figsize=(7.0, 3.6), dpi=130)
        if not combined:
            ax.text(0.5, 0.5, "No skill frequencies available", ha="center", va="center", fontsize=10, color=cls.NEUTRAL)
            ax.axis("off")
            return fig

        skills = [item.skill for item in combined]
        jd_counts = np.array([item.jd_frequency for item in combined])
        res_counts = np.array([item.resume_frequency for item in combined])

        x = np.arange(len(skills))
        width = 0.36

        ax.bar(x - width / 2, jd_counts, width, label="Job Description", color=cls.PRIMARY)
        ax.bar(x + width / 2, res_counts, width, label="Resume", color=cls.SUCCESS)

        ax.set_xticks(x)
        ax.set_xticklabels(skills, rotation=32, ha="right", fontsize=8.5, color="#222222")
        ax.set_ylabel("Mentions", fontsize=9.5, color="#333333")
        ax.set_title("Top Job Description Skills: JD vs. Resume Frequency", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=10)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(frameon=True, fontsize=8.5)

        fig.tight_layout()
        return fig

    @classmethod
    def category_radar_chart(cls, summaries: List[CategorySummary]) -> plt.Figure:
        """Polar radar chart showing skill coverage percentage across JD categories."""
        fig = plt.figure(figsize=(5.4, 4.4), dpi=130)
        if len(summaries) < 3:
            ax = fig.add_subplot(111)
            ax.text(
                0.5,
                0.5,
                "Radar chart requires at least 3 JD skill categories.",
                ha="center",
                va="center",
                fontsize=9.5,
                color=cls.NEUTRAL,
            )
            ax.axis("off")
            return fig

        ax = fig.add_subplot(111, polar=True)
        labels = [s.category.replace(" & ", "\n& ") for s in summaries[:8]]
        values = [s.coverage_percent for s in summaries[:8]]
        angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
        values += values[:1]
        angles += angles[:1]

        ax.plot(angles, values, color=cls.PRIMARY, linewidth=2.2)
        ax.fill(angles, values, color=cls.SECONDARY, alpha=0.22)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, fontsize=7.8, color="#222222")
        ax.set_ylim(0, 100)
        ax.set_yticks([25, 50, 75, 100])
        ax.set_yticklabels(["25%", "50%", "75%", "100%"], fontsize=7.5, color=cls.NEUTRAL)
        ax.set_title("Category Coverage Radar", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=16)
        fig.tight_layout()
        return fig

    @classmethod
    def batch_comparison_chart(cls, batch_rows: List[dict]) -> plt.Figure:
        """Grouped bar chart comparing Composite and Keyword Coverage across multiple JDs."""
        fig, ax = plt.subplots(figsize=(7.0, 3.6), dpi=130)
        if not batch_rows:
            ax.text(0.5, 0.5, "No comparison rows available", ha="center", va="center", color=cls.NEUTRAL)
            ax.axis("off")
            return fig

        labels = [r["Target Role"] for r in batch_rows]
        comp = np.array([r["Composite (%)"] for r in batch_rows])
        cov = np.array([r["Coverage (%)"] for r in batch_rows])
        x = np.arange(len(labels))
        width = 0.35

        ax.bar(x - width / 2, comp, width, label="Composite Score (%)", color=cls.PRIMARY)
        ax.bar(x + width / 2, cov, width, label="Keyword Coverage (%)", color=cls.SUCCESS)

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=8.8)
        ax.set_ylim(0, 110)
        ax.set_ylabel("Score (%)")
        ax.set_title("Multi-Role Match Comparison", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=10)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(fontsize=8.5)
        fig.tight_layout()
        return fig

    @classmethod
    def history_trend_chart(cls, history_df) -> plt.Figure:
        """Line chart tracking Composite and Coverage scores over saved runs."""
        fig, ax = plt.subplots(figsize=(7.0, 3.3), dpi=130)
        if history_df is None or history_df.empty:
            ax.text(0.5, 0.5, "No saved history runs yet", ha="center", va="center", color=cls.NEUTRAL)
            ax.axis("off")
            return fig

        ordered = history_df.sort_values("Run ID")
        x = np.arange(1, len(ordered) + 1)
        ax.plot(x, ordered["Composite (%)"], marker="o", linewidth=2.2, color=cls.PRIMARY, label="Composite (%)")
        ax.plot(x, ordered["Coverage (%)"], marker="s", linewidth=1.8, linestyle="--", color=cls.SUCCESS, label="Coverage (%)")
        ax.set_xticks(x)
        ax.set_xticklabels([f"Run #{rid}" for rid in ordered["Run ID"]], fontsize=8.5)
        ax.set_ylim(0, 105)
        ax.set_ylabel("Score (%)")
        ax.set_title("Resume Match Progress Over Time", fontsize=11, fontweight="bold", color=cls.PRIMARY, pad=10)
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(fontsize=8.5)
        fig.tight_layout()
        return fig
