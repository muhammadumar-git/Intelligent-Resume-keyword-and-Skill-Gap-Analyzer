"""Generates realistic sample PDF/DOCX resumes and Job Descriptions for testing and demo."""

from __future__ import annotations

from pathlib import Path
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


SAMPLE_DIR = Path(__file__).resolve().parent


def create_pdf(path: Path, lines: list[str]) -> None:
    """Write a clean text-based PDF using ReportLab."""
    c = canvas.Canvas(str(path), pagesize=letter)
    width, height = letter
    y = height - 55
    for idx, line in enumerate(lines):
        if idx == 0:
            c.setFont("Helvetica-Bold", 15)
        elif line.isupper() and len(line) < 40:
            c.setFont("Helvetica-Bold", 11)
        else:
            c.setFont("Helvetica", 10)
        c.drawString(50, y, line)
        y -= 17 if idx > 0 else 24
        if y < 55:
            c.showPage()
            y = height - 55
    c.save()


def create_empty_pdf(path: Path) -> None:
    """Create a valid PDF with zero selectable text (simulates a blank/scanned PDF)."""
    c = canvas.Canvas(str(path), pagesize=letter)
    c.showPage()
    c.save()


def create_docx(path: Path, title: str, sections: list[tuple[str, list[str]]]) -> None:
    """Write a clean DOCX resume using python-docx."""
    doc = Document()
    doc.add_heading(title, level=1)
    for heading, bullets in sections:
        doc.add_heading(heading, level=2)
        for bullet in bullets:
            doc.add_paragraph(bullet)
    doc.save(str(path))


def main() -> None:
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Sample Data Scientist Resume (PDF)
    ds_resume_lines = [
        "MUHAMMAD UMAR - Junior Data Scientist",
        "Email: umar.ai@example.com | GitHub: github.com/umar-ai | Islamabad, Pakistan",
        "",
        "PROFESSIONAL SUMMARY",
        "BS Artificial Intelligence student with hands-on experience in Python, data analysis,",
        "and machine learning. Skilled in building clean data pipelines with Pandas and NumPy,",
        "visualizing findings with Matplotlib and Seaborn, and training models with scikit-learn.",
        "",
        "TECHNICAL SKILLS",
        "Languages: Python, SQL, C++",
        "Libraries: NumPy, Pandas, Matplotlib, Seaborn, Scikit-learn, NLTK",
        "Tools & Platforms: Streamlit, Git, GitHub, Jupyter Notebook, VS Code, Excel",
        "Core Concepts: Machine Learning, Data Analysis, Feature Engineering, Statistics,",
        "Natural Language Processing, TF-IDF, Cosine Similarity, Object-Oriented Programming",
        "",
        "PROJECTS",
        "1. Customer Churn Prediction System",
        "- Performed exploratory data analysis and feature engineering using Pandas and NumPy.",
        "- Trained Logistic Regression and Random Forest classifiers in scikit-learn (87% F1).",
        "- Visualized feature importance and ROC curves in Matplotlib.",
        "",
        "2. Intelligent Resume Keyword Analyzer",
        "- Built an OOP Python pipeline for text preprocessing, NLP keyword matching, and TF-IDF.",
        "- Deployed an interactive Streamlit dashboard with CSV export and visual analytics.",
        "",
        "EDUCATION & SOFT SKILLS",
        "BS Artificial Intelligence, PAF-IAST (2025 - Present)",
        "Strong problem solving, teamwork, and technical communication skills.",
    ]
    create_pdf(SAMPLE_DIR / "sample_resume_data_scientist.pdf", ds_resume_lines)

    # 2. Sample ML Engineer Resume (DOCX)
    ml_sections = [
        (
            "Professional Summary",
            [
                "Motivated AI & Machine Learning student experienced in Python, PyTorch, and Scikit-learn.",
                "Passionate about NLP, computer vision, and deploying reproducible ML web apps with Streamlit.",
            ],
        ),
        (
            "Technical Skills",
            [
                "Programming: Python, SQL, Bash, HTML, CSS",
                "AI & ML: Machine Learning, Deep Learning, Natural Language Processing, PyTorch, Scikit-learn, OpenCV",
                "Data Tools: NumPy, Pandas, Matplotlib, SQLite, Jupyter, Google Colab",
                "Engineering: Object-Oriented Programming, Unit Testing (pytest), Git, GitHub, REST API",
            ],
        ),
        (
            "Key Projects",
            [
                "Image Classification with PyTorch: Trained a CNN in PyTorch achieving 92% validation accuracy.",
                "Sentiment Analysis Pipeline: Cleaned social media text with Python, built TF-IDF features, and evaluated models with pytest.",
            ],
        ),
        (
            "Soft Skills",
            [
                "Teamwork, Problem Solving, Communication, and Agile sprint collaboration.",
            ],
        ),
    ]
    create_docx(
        SAMPLE_DIR / "sample_resume_ml_engineer.docx",
        "ANEES AHMED - Machine Learning Intern Candidate",
        ml_sections,
    )

    # 3. Empty PDF for edge-case testing
    create_empty_pdf(SAMPLE_DIR / "sample_resume_empty.pdf")

    # 4. Sample Job Description 1: Data Scientist
    jd_ds = """Job Title: Junior Data Scientist

About the Role:
We are seeking a Junior Data Scientist to join our Analytics & AI team. You will analyze large datasets, build predictive machine learning models, and communicate actionable insights to business stakeholders.

Key Responsibilities:
- Clean, transform, and analyze structured and unstructured data using Python, Pandas, and NumPy.
- Write complex SQL queries against PostgreSQL databases to build ETL data pipelines.
- Develop, validate, and tune Machine Learning models using Scikit-learn and feature engineering best practices.
- Build interactive KPI dashboards in Power BI or Tableau and present statistical analysis clearly.
- Apply Natural Language Processing (NLP), TF-IDF, and Cosine Similarity for text analytics projects.
- Collaborate with engineering teams using Git, GitHub, Docker, and AWS cloud services.

Required Qualifications:
- Strong proficiency in Python and SQL (Python and SQL used daily).
- Hands-on experience with Pandas, NumPy, Matplotlib, and Scikit-learn.
- Solid foundation in Statistics, Data Analysis, and Machine Learning.
- Experience with Docker containerization and AWS (S3, EC2, or SageMaker) is highly desired.
- Familiarity with Power BI or Tableau for executive reporting.
- Strong communication, problem solving, and teamwork skills.
"""
    (SAMPLE_DIR / "sample_jd_data_scientist.txt").write_text(jd_ds, encoding="utf-8")

    # 5. Sample Job Description 2: AI / ML Engineering Intern
    jd_ai = """Job Title: AI & Machine Learning Engineering Intern

Role Overview:
Join our Applied AI engineering team to prototype, test, and deploy modern Machine Learning and Deep Learning solutions.

Requirements:
- Proficiency in Python with clean Object-Oriented Programming (OOP) practices.
- Practical experience with Machine Learning, Deep Learning, PyTorch or TensorFlow, and Scikit-learn.
- Experience with Natural Language Processing (NLP) or Large Language Models (LLMs) and Hugging Face Transformers.
- Ability to build model-serving APIs with FastAPI or Streamlit prototypes.
- Experience with Git, GitHub, Docker, Linux, and automated Unit Testing using pytest.
- Basic knowledge of CI/CD workflows and PostgreSQL or MongoDB databases.
- Strong analytical problem solving and teamwork abilities.
"""
    (SAMPLE_DIR / "sample_jd_ai_intern.txt").write_text(jd_ai, encoding="utf-8")

    print("Sample dataset generated successfully in:", SAMPLE_DIR)


if __name__ == "__main__":
    main()
