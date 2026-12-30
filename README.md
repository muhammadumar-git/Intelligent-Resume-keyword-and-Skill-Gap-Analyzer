# Intelligent Resume Keyword & Skill Gap Analyzer

**Course:** COMP-212L — Programming for AI Lab  
**Institution:** Pak-Austria Fachhochschule: Institute of Applied Sciences and Technology (PAF-IAST), School of Computing Sciences  
**Track:** Data Analytics & ML  

### Group Members (BS AI – Orange)
| Sr. # | Student Name | Roll / Registration # | Assigned Core Role |
| :---: | :--- | :--- | :--- |
| 1 (Lead) | Muhammad Umar | `B25F0937AI198` | AI Algorithm Design & Matching Logic |
| 2 | Malak Khalilullah Khan | `B25F2146AI020` | Data Processing & Feature Engineering |
| 3 | Anees Ahmed | `B25F1833AI025` | Streamlit Interface & Integration |

---

## Overview
The **Intelligent Resume Keyword & Skill Gap Analyzer** is a modular, object-oriented Python application that compares an uploaded resume (`.pdf` or `.docx`) against a target job description. It extracts technical and professional skills using a maintainable skill dictionary, computes a transparent keyword coverage score alongside **TF-IDF + cosine similarity** (`scikit-learn`), identifies missing and underrepresented skills, and presents actionable skill-gap recommendations in an interactive **Streamlit** dashboard.

> **Disclaimer:** This tool is intended for **guidance only**. Its match score does not guarantee employment outcomes and should **not** be used for automated hiring decisions.

---

## Implemented Features
1. **Resume & Job Description Input (`src/document_parser.py`):** Supports `.pdf` (via `pypdf`) and `.docx` (via `python-docx`, including table extraction) with strict validation for unsupported formats, empty files, password-protected/corrupted files, scanned/image-only PDFs, and insufficient text.
2. **Text Preprocessing & Skill Extraction (`src/text_preprocessor.py`, `src/skill_extractor.py`):** Normalizes Unicode text, removes URLs/emails/phone numbers/formatting noise while preserving technical symbols (`C++`, `C#`, `Node.js`, `CI/CD`), and extracts canonical skills + aliases from `data/skills_dictionary.json`.
3. **Resume-to-Job Matching (`src/matcher.py`):** Calculates matched/missing skill counts, a transparent **Keyword Coverage Score**, **TF-IDF Cosine Similarity** (`scikit-learn`), and a configurable weighted **Composite Match Score**.
4. **Skill-Gap Report (`src/gap_analyzer.py`):** Categorizes matched, missing (prioritized by JD frequency), underrepresented, and additional skills, calculates category-level coverage, and generates actionable learning/highlighting suggestions.
5. **Interactive Streamlit Dashboard (`app.py`, `src/visualizer.py`):** Displays KPI metrics, transparent formula breakdown, four Matplotlib charts, filterable Pandas tables, CSV export, preprocessed text inspector, and built-in demo presets.

---

## Project Structure
```text
intelligent-resume-analyzer/
├── app.py                          # Interactive Streamlit dashboard
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── data/
│   └── skills_dictionary.json      # Maintainable skill dictionary (66+ skills, 9 categories)
├── src/
│   ├── __init__.py
│   ├── models.py                   # Typed dataclasses for pipeline outputs
│   ├── document_parser.py          # PDF/DOCX extraction & input validation
│   ├── text_preprocessor.py        # Text normalization & stopword filtering
│   ├── skill_extractor.py          # Boundary-safe dictionary skill matching
│   ├── matcher.py                  # Keyword coverage & TF-IDF cosine similarity
│   ├── gap_analyzer.py             # Skill-gap reporting & suggestions
│   ├── visualizer.py               # Matplotlib chart builders
│   └── analyzer_pipeline.py        # End-to-end OOP pipeline orchestrator
├── sample_data/                    # Sample PDF/DOCX resumes & JDs
└── tests/
    └── test_analyzer.py            # Automated pytest suite
```

---

## Setup & Running Locally
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Regenerate sample PDF/DOCX files
python sample_data/generate_samples.py

# 3. Run automated tests
pytest -v

# 4. Launch the Streamlit dashboard
streamlit run app.py
```
