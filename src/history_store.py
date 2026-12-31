"""Backend module: SQLite persistence layer for tracking analysis history."""

from __future__ import annotations

import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import pandas as pd

from .models import AnalysisReport


class AnalysisHistoryStore:
    """Stores and retrieves resume-to-JD analysis runs in a local SQLite database."""

    def __init__(self, db_path: Optional[Path | str] = None) -> None:
        if db_path is None:
            db_path = Path(__file__).resolve().parent.parent / "data" / "analysis_history.db"
        self.db_path = Path(db_path)
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()
        except (OSError, sqlite3.OperationalError):
            # Fallback for read-only cloud/container filesystems
            self.db_path = Path(tempfile.gettempdir()) / "resume_analyzer_history.db"
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path))

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS analysis_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    resume_filename TEXT NOT NULL,
                    job_label TEXT NOT NULL,
                    composite_score REAL NOT NULL,
                    keyword_coverage REAL NOT NULL,
                    tfidf_similarity REAL NOT NULL,
                    matched_skills INTEGER NOT NULL,
                    missing_skills INTEGER NOT NULL,
                    total_jd_skills INTEGER NOT NULL,
                    match_band TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_run(self, report: AnalysisReport, job_label: str = "Target Role") -> int:
        """Persist an AnalysisReport summary row and return its new record ID."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        m = report.metrics
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO analysis_runs (
                    timestamp, resume_filename, job_label,
                    composite_score, keyword_coverage, tfidf_similarity,
                    matched_skills, missing_skills, total_jd_skills, match_band
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ts,
                    report.resume_filename,
                    job_label.strip() or "Target Role",
                    m.composite_match_score,
                    m.keyword_coverage_score,
                    m.tfidf_cosine_similarity,
                    m.matched_skill_count,
                    m.missing_skill_count,
                    m.total_jd_skill_count,
                    m.match_band,
                ),
            )
            conn.commit()
            return int(cur.lastrowid)

    def fetch_history_df(self, limit: int = 50) -> pd.DataFrame:
        """Return recent analysis runs as a Pandas DataFrame."""
        with self._connect() as conn:
            df = pd.read_sql_query(
                """
                SELECT
                    id AS "Run ID",
                    timestamp AS "Timestamp",
                    resume_filename AS "Resume",
                    job_label AS "Target Role",
                    composite_score AS "Composite (%)",
                    keyword_coverage AS "Coverage (%)",
                    tfidf_similarity AS "TF-IDF (%)",
                    matched_skills AS "Matched",
                    missing_skills AS "Missing",
                    match_band AS "Match Band"
                FROM analysis_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                conn,
                params=(limit,),
            )
        return df

    def clear_history(self) -> None:
        """Delete all stored analysis history records."""
        with self._connect() as conn:
            conn.execute("DELETE FROM analysis_runs")
            conn.commit()
