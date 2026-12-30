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
The **Intelligent Resume Keyword & Skill Gap Analyzer** is a full-framework, modular Object-Oriented Python application with a 5-page interactive **Streamlit** frontend and a clean layered backend (`src/` + `ui/` + SQLite persistence). It extracts text from uploaded `.pdf` or `.docx` resumes (or pasted text), normalizes technical keywords, computes a transparent **Keyword Coverage Score** and **TF-IDF Cosine Similarity** (`scikit-learn`), evaluates **Resume Structure & ATS Readiness**, tracks progress over time in **SQLite**, and exports reports in **CSV, JSON, and PDF**.

> **Disclaimer:** This tool is intended for **guidance only**. Its match score does not guarantee employment outcomes and should **not** be used for automated hiring decisions.

---

## Key Features (Proposal + Full-Framework Enhancements)
1. **Multi-Format Input & Validation (`src/document_parser.py`):** Supports `.pdf` (`pypdf`), `.docx` (`python-docx`, paragraphs + tables), and plain text with strict validation for unsupported formats, empty/corrupted files, scanned PDFs, and brief JDs.
2. **Preprocessing & Maintainable Skill Dictionary (`src/text_preprocessor.py`, `src/skill_extractor.py`):** Preserves technical symbols (`C++`, `C#`, `Node.js`, `CI/CD`) and uses boundary-safe regex matching over `data/skills_dictionary.json` — plus a live UI **Skill Dictionary Manager** to search and add custom skills/aliases.
3. **Hybrid Matching Engine (`src/matcher.py`):** Transparent Keyword Coverage Score + `scikit-learn` TF-IDF Cosine Similarity (1–2 n-grams) + configurable Composite Match Score + **Multi-Role Batch Comparison**.
4. **Skill-Gap & Resume Structure Analysis (`src/gap_analyzer.py`, `src/section_analyzer.py`):** Identifies matched, missing (prioritized), underrepresented, and additional skills alongside 6-section ATS completeness and quantified-metrics checks.
5. **5-Page Modular Streamlit Frontend (`app.py`, `ui/`, `src/visualizer.py`, `src/history_store.py`, `src/report_exporter.py`):**
   * **Single Resume Analyzer** (5 KPIs, 5 Matplotlib charts including Category Radar, CSV/PDF/JSON export)
   * **Multi-Role Batch Comparison** (rank 1 resume against multiple JDs)
   * **Skill Dictionary Manager** (browse, search, add custom skills)
   * **Analysis History (SQLite)** (track score improvements over time)
   * **Architecture & Methodology** (interactive Viva overview)

---

## Project Architecture
```text
intelligent-resume-analyzer/
├── app.py                          # 5-page Streamlit application router
├── requirements.txt                # Reproducible Python dependencies
├── pytest.ini                      # Pytest configuration
├── .streamlit/config.toml          # PAF-IAST light theme configuration
├── data/
│   └── skills_dictionary.json      # Maintainable skill dictionary (66+ skills, 9 categories)
├── src/                            # Modular OOP Backend
│   ├── models.py                   # Typed dataclasses
│   ├── document_parser.py          # PDF/DOCX extraction & validation
│   ├── text_preprocessor.py        # Normalization & stopword filtering
│   ├── skill_extractor.py          # Boundary-safe regex matching & custom skill persistence
│   ├── matcher.py                  # Keyword coverage & TF-IDF cosine similarity
│   ├── gap_analyzer.py             # Skill-gap reporting & actionable guidance
│   ├── section_analyzer.py         # 6-section ATS structure & quantified metrics analyzer
│   ├── history_store.py            # SQLite persistence layer for past runs
│   ├── report_exporter.py          # Downloadable PDF & JSON report generator
│   ├── visualizer.py               # Matplotlib charts (bar, donut, category, radar, frequency, trend)
│   └── analyzer_pipeline.py        # End-to-end OOP pipeline facade & batch comparison
├── ui/                             # Modular Frontend Components
│   ├── styles.py                   # Custom CSS design tokens
│   └── components.py               # Reusable KPI, badge, formula & structure components
├── sample_data/                    # Sample PDF/DOCX resumes & JDs
└── tests/
    └── test_analyzer.py            # 19 automated pytest unit & integration tests
```

---

## Setup & Running Locally
```bash
git clone https://github.com/muhammadumar-git/Intelligent-Resume-keyword-and-Skill-Gap-Analyzer.git
cd Intelligent-Resume-keyword-and-Skill-Gap-Analyzer
pip install -r requirements.txt
pytest -v
streamlit run app.py
```
