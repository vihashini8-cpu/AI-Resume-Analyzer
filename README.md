# AI Resume Analyzer & ATS Score Predictor

A production-ready web application that analyzes uploaded resumes, extracts technical skills, predicts ATS (Applicant Tracking System) compatibility scores, identifies missing skills, and provides actionable improvement recommendations.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## Project Overview

Recruiters and ATS platforms often filter resumes before a human ever reads them. This project helps job seekers understand how well their resume aligns with a target job description using NLP techniques such as **TF-IDF vectorization** and **cosine similarity**.

The application provides:

- Automated PDF text extraction
- Skill detection across programming, ML/AI, cloud, and data domains
- ATS score prediction (0–100)
- Missing skill identification
- Resume strength evaluation
- Personalized improvement suggestions
- Downloadable analysis report

---

## Features

| Feature | Description |
|---------|-------------|
| **Resume Upload** | Upload PDF resumes and extract text automatically |
| **Skill Extraction** | Detect programming languages, ML/AI, cloud, and data skills |
| **ATS Score Predictor** | Compare resume vs. job description using TF-IDF + cosine similarity |
| **Missing Skills** | Highlight skills in the JD that are absent from the resume |
| **Strength Analysis** | Rate resume as Weak, Average, Strong, or Excellent |
| **Recommendations** | Actionable tips to improve ATS performance |
| **Dashboard** | Modern UI with score cards, skill chips, and section analysis |
| **Download Report** | Export a full text analysis report |
| **Resume Summary** | Auto-generated professional summary |
| **Skill Match %** | Percentage of job skills found in the resume |

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | Streamlit |
| Backend | Python |
| ML / NLP | Scikit-Learn, TF-IDF, Cosine Similarity |
| Data Processing | Pandas, NumPy |
| PDF Parsing | PyPDF2 |

---

## Installation Steps

### 1. Clone or download the project

```bash
git clone <your-repo-url>
cd "AI Resume Analyzer"
```

### 2. Create a virtual environment (recommended)

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Usage Instructions

### Start the application

```bash
streamlit run app.py
```

The app opens in your default browser (typically at `http://localhost:8501`).

### Analyze a resume

1. **Upload** your resume as a PDF using the sidebar file uploader.
2. **Select** a sample job description or paste your own in the text area.
3. Click **Analyze Resume** to run the full pipeline.
4. Review the **dashboard** for ATS score, skills, missing skills, strength rating, and recommendations.
5. Click **Download Analysis Report** to save a text summary.

### Sample job descriptions

Pre-loaded sample roles are available in:

```
sample_data/sample_job_descriptions.txt
```

Roles include Machine Learning Engineer, Data Analyst, Full Stack Developer, Cloud DevOps Engineer, and AI/NLP Engineer.

---

## Project Structure

```
AI-Resume-Analyzer/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
├── .gitignore                      # Git ignore rules
│
├── assets/
│   └── screenshots/                # Place app screenshots here
│
├── utils/
│   ├── __init__.py
│   ├── parser.py                   # PDF text extraction
│   ├── analyzer.py                 # Skill extraction & ATS scoring
│   └── recommendations.py          # Improvement suggestions & reports
│
├── sample_data/
│   └── sample_job_descriptions.txt # Sample JD templates
│
└── models/
    ├── __init__.py
    └── skills_database.py          # Curated skills & section keywords
```

---

## How It Works

### ATS Score Calculation

1. Resume text and job description are vectorized using **TF-IDF** (Term Frequency–Inverse Document Frequency).
2. **Cosine similarity** measures semantic overlap between the two documents.
3. The similarity score is scaled to a **0–100 ATS score**.

### Skill Extraction

Skills are matched against a curated database organized by category:

- Programming Languages (Python, Java, C++, etc.)
- ML / AI (TensorFlow, PyTorch, NLP, etc.)
- Data & Analytics (SQL, Pandas, Power BI, etc.)
- Cloud & DevOps (AWS, Azure, Docker, Kubernetes, etc.)

### Strength Rating

The resume is evaluated on:

- Number of detected skills
- Presence of key sections (Experience, Education, Projects, etc.)
- Skill coverage vs. job description
- Measurable achievements (percentages, metrics, impact statements)

---

## Screenshots

> Add screenshots of the dashboard after running the app.

| Dashboard | Skills Analysis |
|-----------|-----------------|
| `assets/screenshots/dashboard.png` | `assets/screenshots/skills.png` |

---

## Future Improvements

- [ ] Support DOCX and TXT resume formats
- [ ] OCR for scanned/image-based PDF resumes
- [ ] Multi-resume batch comparison
- [ ] Industry-specific skill taxonomies
- [ ] PDF report export with charts
- [ ] User authentication and analysis history
- [ ] Integration with job board APIs
- [ ] Fine-tuned transformer models for semantic matching
- [ ] Resume template generator based on gap analysis

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Empty text after upload | PDF may be image-based; use a text-based PDF or add OCR |
| Low ATS score | Align resume keywords with the job description |
| No skills detected | Ensure skill names appear explicitly in the resume |
| Import errors | Verify virtual environment is active and dependencies installed |

---

## License

This project is open source and available for educational and portfolio use.

---

## Author

Built as a production-ready NLP and ML portfolio project demonstrating resume analysis, ATS scoring, and Streamlit dashboard development.
