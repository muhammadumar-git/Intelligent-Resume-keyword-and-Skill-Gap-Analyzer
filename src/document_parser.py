"""Feature 1: Resume document parsing and input validation (PDF and DOCX)."""

from __future__ import annotations

import io
from pathlib import Path
from typing import BinaryIO, Union

from docx import Document
from pypdf import PdfReader

from .models import DocumentExtractionResult


class DocumentParseError(Exception):
    """Raised when a resume file cannot be validated or parsed cleanly."""


class ResumeParser:
    """Extracts plain text from supported resume file formats (PDF, DOCX).

    Provides strict validation for unsupported extensions, empty uploads,
    corrupted archives, and image-only/empty documents.
    """

    SUPPORTED_EXTENSIONS = {".pdf", ".docx"}
    MIN_MEANINGFUL_WORDS = 15

    def __init__(self, max_file_size_mb: float = 10.0) -> None:
        self.max_file_size_bytes = int(max_file_size_mb * 1024 * 1024)

    def parse_file(self, file_path: Union[str, Path]) -> DocumentExtractionResult:
        """Parse a resume from a filesystem path."""
        path = Path(file_path)
        if not path.exists():
            raise DocumentParseError(f"File not found: {path.name}")
        raw_bytes = path.read_bytes()
        return self.parse_bytes(raw_bytes, filename=path.name)

    def parse_uploaded_file(
        self, file_obj: BinaryIO, filename: str
    ) -> DocumentExtractionResult:
        """Parse a resume from an uploaded file-like stream (e.g., Streamlit)."""
        if file_obj is None:
            raise DocumentParseError("No resume file was provided.")
        file_obj.seek(0)
        raw_bytes = file_obj.read()
        return self.parse_bytes(raw_bytes, filename=filename)

    def parse_bytes(
        self, raw_bytes: bytes, filename: str
    ) -> DocumentExtractionResult:
        """Validate and extract text from raw file bytes."""
        if not filename:
            raise DocumentParseError("Uploaded file is missing a filename.")

        extension = Path(filename).suffix.lower()
        if extension not in self.SUPPORTED_EXTENSIONS:
            supported = ", ".join(sorted(self.SUPPORTED_EXTENSIONS))
            raise DocumentParseError(
                f"Unsupported file format '{extension or 'unknown'}'. "
                f"Please upload a {supported} file."
            )

        if not raw_bytes:
            raise DocumentParseError(
                f"The file '{filename}' is empty (0 bytes). Please upload a valid resume."
            )

        if len(raw_bytes) > self.max_file_size_bytes:
            limit_mb = self.max_file_size_bytes / (1024 * 1024)
            raise DocumentParseError(
                f"The file '{filename}' exceeds the {limit_mb:.0f} MB size limit."
            )

        if extension == ".pdf":
            text, page_count = self._extract_pdf(raw_bytes, filename)
            file_type = "PDF"
        else:
            text, page_count = self._extract_docx(raw_bytes, filename)
            file_type = "DOCX"

        cleaned_check = text.strip()
        if not cleaned_check:
            raise DocumentParseError(
                f"No selectable text could be extracted from '{filename}'. "
                "If this is a scanned or image-based PDF, please upload a text-based PDF or DOCX file."
            )

        words = cleaned_check.split()
        warnings = []
        if len(words) < self.MIN_MEANINGFUL_WORDS:
            warnings.append(
                f"The extracted resume text is very short ({len(words)} words). "
                "Results may be less reliable; verify that the full resume content was extracted."
            )

        return DocumentExtractionResult(
            filename=filename,
            file_type=file_type,
            raw_text=text,
            page_count=page_count,
            char_count=len(cleaned_check),
            word_count=len(words),
            warnings=warnings,
        )

    def _extract_pdf(self, raw_bytes: bytes, filename: str) -> tuple[str, int]:
        """Extract text page-by-page from a PDF byte buffer."""
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            if reader.is_encrypted:
                raise DocumentParseError(
                    f"The PDF '{filename}' is password-protected and cannot be read."
                )
            pages_text = []
            for page in reader.pages:
                extracted = page.extract_text() or ""
                if extracted.strip():
                    pages_text.append(extracted)
            return "\n".join(pages_text), len(reader.pages)
        except DocumentParseError:
            raise
        except Exception as exc:
            raise DocumentParseError(
                f"Could not read PDF '{filename}'. The file may be corrupted ({exc})."
            ) from exc

    def _extract_docx(self, raw_bytes: bytes, filename: str) -> tuple[str, int]:
        """Extract text from paragraphs and tables inside a DOCX byte buffer."""
        try:
            doc = Document(io.BytesIO(raw_bytes))
            chunks = []
            for paragraph in doc.paragraphs:
                if paragraph.text and paragraph.text.strip():
                    chunks.append(paragraph.text.strip())

            # Resumes frequently place skills or experience in tables.
            for table in doc.tables:
                for row in table.rows:
                    row_cells = [
                        cell.text.strip() for cell in row.cells if cell.text.strip()
                    ]
                    if row_cells:
                        chunks.append(" | ".join(row_cells))

            return "\n".join(chunks), 1
        except Exception as exc:
            raise DocumentParseError(
                f"Could not read DOCX '{filename}'. The file may be corrupted ({exc})."
            ) from exc

    @staticmethod
    def validate_job_description(jd_text: str, min_words: int = 10) -> tuple[str, list[str]]:
        """Validate pasted/entered job description text and return warnings if short."""
        if not jd_text or not jd_text.strip():
            raise DocumentParseError(
                "Job description cannot be empty. Please paste or enter a job description."
            )
        cleaned = jd_text.strip()
        word_count = len(cleaned.split())
        if word_count < 3:
            raise DocumentParseError(
                "Job description has insufficient text (fewer than 3 words). "
                "Please provide a complete job description."
            )
        warnings = []
        if word_count < min_words:
            warnings.append(
                f"The job description is quite brief ({word_count} words). "
                "Adding responsibilities and required skills improves accuracy."
            )
        return cleaned, warnings
