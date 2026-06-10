"""
AI Resume Analyzer & ATS Score Predictor
Streamlit web application for resume analysis and job matching.
"""

import os
from pathlib import Path

import streamlit as st

from utils.analyzer import (
    analyze_job_description,
    analyze_resume_strength,
    compute_ats_score,
    compute_skill_match_percentage,
    extract_skills,
    generate_resume_summary,
    get_all_found_skills,
    find_missing_skills,
)
from utils.parser import ResumeParseError, extract_text_from_pdf
from utils.recommendations import format_analysis_report, generate_recommendations

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Resume Analyzer & ATS Score Predictor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_JD_PATH = BASE_DIR / "sample_data" / "sample_job_descriptions.txt"


# ---------------------------------------------------------------------------
# Custom styling
# ---------------------------------------------------------------------------
def inject_custom_css() -> None:
    """Inject modern dashboard styling."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif;
            }

            .main-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 2rem 2.5rem;
                border-radius: 16px;
                color: white;
                margin-bottom: 1.5rem;
                box-shadow: 0 10px 40px rgba(102, 126, 234, 0.25);
            }

            .main-header h1 {
                margin: 0;
                font-size: 2rem;
                font-weight: 700;
            }

            .main-header p {
                margin: 0.5rem 0 0 0;
                opacity: 0.92;
                font-size: 1.05rem;
            }

            .metric-card {
                background: #ffffff;
                border: 1px solid #e8ecf1;
                border-radius: 14px;
                padding: 1.25rem 1.5rem;
                box-shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
                height: 100%;
            }

            .metric-label {
                color: #64748b;
                font-size: 0.85rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                margin-bottom: 0.35rem;
            }

            .metric-value {
                font-size: 2rem;
                font-weight: 700;
                color: #0f172a;
                line-height: 1.1;
            }

            .metric-sub {
                color: #64748b;
                font-size: 0.9rem;
                margin-top: 0.35rem;
            }

            .rating-excellent { color: #059669; }
            .rating-strong { color: #2563eb; }
            .rating-average { color: #d97706; }
            .rating-weak { color: #dc2626; }

            .skill-chip {
                display: inline-block;
                background: #eef2ff;
                color: #4338ca;
                padding: 0.35rem 0.75rem;
                border-radius: 999px;
                margin: 0.2rem;
                font-size: 0.85rem;
                font-weight: 500;
            }

            .missing-chip {
                display: inline-block;
                background: #fef2f2;
                color: #b91c1c;
                padding: 0.35rem 0.75rem;
                border-radius: 999px;
                margin: 0.2rem;
                font-size: 0.85rem;
                font-weight: 500;
            }

            .section-box {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 1rem 1.25rem;
                margin-bottom: 0.75rem;
            }

            .stDownloadButton button {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 10px;
                font-weight: 600;
            }

            div[data-testid="stSidebar"] {
                background-color: #f8fafc;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render application header banner."""
    st.markdown(
        """
        <div class="main-header">
            <h1>📄 AI Resume Analyzer & ATS Score Predictor</h1>
            <p>Upload your resume, compare it against a job description, and get actionable ATS insights.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def load_sample_job_descriptions() -> dict:
    """
    Load sample job descriptions from file.

    Returns:
        Dictionary mapping job titles to description text.
    """
    samples = {}
    if not SAMPLE_JD_PATH.exists():
        return samples

    content = SAMPLE_JD_PATH.read_text(encoding="utf-8")
    blocks = [block.strip() for block in content.split("---") if block.strip()]

    for block in blocks:
        lines = block.splitlines()
        title = "Sample Role"
        for line in lines:
            if line.lower().startswith("job title:"):
                title = line.split(":", 1)[1].strip()
                break
        samples[title] = block

    return samples


def get_rating_class(rating: str) -> str:
    """Return CSS class for strength rating color."""
    mapping = {
        "Excellent": "rating-excellent",
        "Strong": "rating-strong",
        "Average": "rating-average",
        "Weak": "rating-weak",
    }
    return mapping.get(rating, "rating-average")


def render_metric_card(label: str, value: str, subtitle: str = "") -> None:
    """Render a styled metric card."""
    subtitle_html = f'<div class="metric-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_skill_chips(skills: list, css_class: str = "skill-chip") -> None:
    """Render skills as styled chips."""
    if not skills:
        st.info("No items to display.")
        return
    chips = "".join(f'<span class="{css_class}">{skill}</span>' for skill in skills)
    st.markdown(chips, unsafe_allow_html=True)


def run_analysis(resume_text: str, job_description: str, file_name: str) -> dict:
    """
    Execute full resume analysis pipeline.

    Args:
        resume_text: Extracted resume content.
        job_description: Target job description text.
        file_name: Uploaded file name for reporting.

    Returns:
        Complete analysis results dictionary.
    """
    skills_by_category = extract_skills(resume_text)
    resume_skills = get_all_found_skills(skills_by_category)

    jd_skills_by_category = analyze_job_description(job_description)
    job_skills = get_all_found_skills(jd_skills_by_category)

    ats_results = compute_ats_score(resume_text, job_description)
    missing = find_missing_skills(resume_skills, job_skills)
    skill_match_pct = compute_skill_match_percentage(resume_skills, job_skills)
    strength = analyze_resume_strength(resume_text, skills_by_category, job_skills)
    summary = generate_resume_summary(resume_text, skills_by_category)
    recommendations = generate_recommendations(
        strength_analysis=strength,
        missing_skills=missing,
        ats_score=ats_results["ats_score"],
        skill_match_percentage=skill_match_pct,
        skills_by_category=skills_by_category,
    )

    report = format_analysis_report(
        candidate_name=file_name,
        summary=summary,
        ats_results=ats_results,
        skills_by_category=skills_by_category,
        missing_skills=missing,
        strength_analysis=strength,
        recommendations=recommendations,
        skill_match_percentage=skill_match_pct,
        job_title="Custom / Selected Job Description",
    )

    return {
        "skills_by_category": skills_by_category,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "ats_results": ats_results,
        "missing_skills": missing,
        "skill_match_percentage": skill_match_pct,
        "strength": strength,
        "summary": summary,
        "recommendations": recommendations,
        "report": report,
    }


def render_dashboard(results: dict) -> None:
    """Render analysis dashboard with all result sections."""
    ats = results["ats_results"]
    strength = results["strength"]
    rating_class = get_rating_class(strength["rating"])

    st.markdown("## 📊 Analysis Dashboard")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("ATS Score", f"{ats['ats_score']:.1f}", "Out of 100")
    with col2:
        render_metric_card(
            "Match %",
            f"{ats['match_percentage']:.1f}%",
            "TF-IDF cosine similarity",
        )
    with col3:
        render_metric_card(
            "Skill Match",
            f"{results['skill_match_percentage']:.1f}%",
            "JD skills found in resume",
        )
    with col4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Strength Rating</div>
                <div class="metric-value {rating_class}">{strength['rating']}</div>
                <div class="metric-sub">Score: {strength['total_score']:.1f} / 100</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.markdown("### 📝 Resume Summary")
        st.markdown(f'<div class="section-box">{results["summary"]}</div>', unsafe_allow_html=True)

        st.markdown("### ✅ Skills Found")
        if results["skills_by_category"]:
            for category, skills in results["skills_by_category"].items():
                st.markdown(f"**{category}**")
                render_skill_chips(skills)
        else:
            st.warning("No predefined technical skills detected in the resume.")

    with right:
        st.markdown("### ❌ Missing Skills")
        if results["missing_skills"]:
            render_skill_chips(results["missing_skills"], css_class="missing-chip")
        else:
            st.success("Great! No missing skills detected for this job description.")

        st.markdown("### 📋 Section Analysis")
        for section, present in strength["sections"].items():
            icon = "✅" if present else "⚠️"
            status = "Present" if present else "Missing"
            st.markdown(f"{icon} **{section.title()}**: {status}")

        measurable = strength.get("has_measurable_achievements", False)
        measure_icon = "✅" if measurable else "⚠️"
        measure_status = "Detected" if measurable else "Not detected"
        st.markdown(f"{measure_icon} **Measurable Achievements**: {measure_status}")

    st.markdown("---")
    st.markdown("### 💡 Improvement Recommendations")
    for index, tip in enumerate(results["recommendations"], start=1):
        st.markdown(f"{index}. {tip}")

    st.markdown("---")
    st.download_button(
        label="⬇️ Download Analysis Report",
        data=results["report"],
        file_name="resume_analysis_report.txt",
        mime="text/plain",
        use_container_width=True,
    )


def main() -> None:
    """Main application entry point."""
    inject_custom_css()
    render_header()

    sample_jobs = load_sample_job_descriptions()

    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        st.markdown("Upload a PDF resume and provide a job description to begin analysis.")

        uploaded_file = st.file_uploader(
            "Upload Resume (PDF)",
            type=["pdf"],
            help="Only PDF resumes are supported in this version.",
        )

        st.markdown("---")
        st.markdown("### 💼 Job Description")

        sample_choice = st.selectbox(
            "Load Sample Job Description",
            options=["-- Custom --"] + list(sample_jobs.keys()),
            help="Choose a sample role or write your own description below.",
        )

        default_jd = ""
        if sample_choice != "-- Custom --":
            default_jd = sample_jobs.get(sample_choice, "")

        job_description = st.text_area(
            "Job Description Text",
            value=default_jd,
            height=280,
            placeholder="Paste the target job description here...",
        )

        analyze_clicked = st.button("🚀 Analyze Resume", use_container_width=True, type="primary")

        st.markdown("---")
        st.markdown("#### About")
        st.caption(
            "This tool uses TF-IDF vectorization and cosine similarity to estimate "
            "ATS compatibility, extracts skills by category, and generates improvement tips."
        )

    if analyze_clicked:
        if uploaded_file is None:
            st.error("Please upload a PDF resume before running analysis.")
            return

        if not job_description.strip():
            st.error("Please provide a job description to compare against.")
            return

        with st.spinner("Analyzing resume... extracting skills and computing ATS score..."):
            try:
                resume_text = extract_text_from_pdf(uploaded_file)
                results = run_analysis(
                    resume_text=resume_text,
                    job_description=job_description,
                    file_name=uploaded_file.name,
                )
                st.session_state["analysis_results"] = results
                st.session_state["resume_preview"] = resume_text[:1500]
            except ResumeParseError as exc:
                st.error(str(exc))
                return
            except Exception as exc:
                st.error(f"An unexpected error occurred during analysis: {exc}")
                return

    if "analysis_results" in st.session_state:
        render_dashboard(st.session_state["analysis_results"])

        with st.expander("🔍 View Extracted Resume Text (Preview)"):
            st.text(st.session_state.get("resume_preview", ""))
    else:
        st.info("👈 Upload a resume and job description in the sidebar, then click **Analyze Resume**.")

        st.markdown("### ✨ Features")
        feature_cols = st.columns(3)
        features = [
            ("📤 Resume Upload", "Extract text automatically from PDF resumes."),
            ("🎯 ATS Scoring", "TF-IDF + cosine similarity against job descriptions."),
            ("🧠 Skill Detection", "Find programming, ML/AI, cloud, and data skills."),
            ("❌ Gap Analysis", "Identify missing skills compared to the job posting."),
            ("📈 Strength Rating", "Evaluate sections, coverage, and achievements."),
            ("💡 Smart Tips", "Get personalized improvement recommendations."),
        ]
        for index, (title, desc) in enumerate(features):
            with feature_cols[index % 3]:
                st.markdown(f"**{title}**")
                st.caption(desc)


if __name__ == "__main__":
    main()
