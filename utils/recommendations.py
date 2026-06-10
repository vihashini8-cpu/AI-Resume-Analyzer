"""
Recommendation engine for resume improvement suggestions.
"""

from typing import Dict, List


def generate_recommendations(
    strength_analysis: Dict,
    missing_skills: List[str],
    ats_score: float,
    skill_match_percentage: float,
    skills_by_category: Dict[str, List[str]],
) -> List[str]:
    """
    Generate actionable improvement recommendations based on analysis results.

    Args:
        strength_analysis: Output from analyze_resume_strength().
        missing_skills: Skills required by JD but absent in resume.
        ats_score: ATS compatibility score (0-100).
        skill_match_percentage: Percentage of JD skills matched.
        skills_by_category: Categorized skills found in the resume.

    Returns:
        Ordered list of recommendation strings.
    """
    recommendations: List[str] = []
    sections = strength_analysis.get("sections", {})

    if ats_score < 50:
        recommendations.append(
            "Improve keyword coverage by aligning resume language with the job description."
        )
    elif ats_score < 75:
        recommendations.append(
            "Strengthen ATS alignment by mirroring important terms from the job posting."
        )

    if skill_match_percentage < 60 and missing_skills:
        preview = ", ".join(missing_skills[:5])
        recommendations.append(
            f"Add missing high-priority skills such as: {preview}."
        )
    elif missing_skills:
        recommendations.append(
            f"Consider adding these job-relevant skills: {', '.join(missing_skills[:6])}."
        )

    cloud_skills = skills_by_category.get("Cloud & DevOps", [])
    if not cloud_skills and any(
        skill.lower() in {"aws", "azure", "docker", "kubernetes", "gcp", "google cloud"}
        for skill in missing_skills
    ):
        recommendations.append(
            "Add cloud technologies (AWS, Azure, Docker, Kubernetes) to improve role fit."
        )

    if not sections.get("projects", False):
        recommendations.append(
            "Add a dedicated Projects section with measurable outcomes and tech stack details."
        )

    if not sections.get("experience", False):
        recommendations.append(
            "Include a clear Experience section with role titles, dates, and responsibilities."
        )

    if not sections.get("education", False):
        recommendations.append(
            "Add an Education section with degree, institution, and graduation timeline."
        )

    if not sections.get("certifications", False):
        recommendations.append(
            "Add certifications (cloud, data, or domain-specific) to boost credibility."
        )

    if not strength_analysis.get("has_measurable_achievements", False):
        recommendations.append(
            "Include measurable achievements (percentages, revenue impact, time saved, team size)."
        )

    ml_skills = skills_by_category.get("ML / AI", [])
    if not ml_skills and any(
        skill.lower() in {"machine learning", "deep learning", "tensorflow", "pytorch"}
        for skill in missing_skills
    ):
        recommendations.append(
            "Highlight ML/AI skills and projects if targeting data science or AI roles."
        )

    if strength_analysis.get("skills_count", 0) < 6:
        recommendations.append(
            "Expand technical skills coverage to demonstrate broader competency."
        )

    if strength_analysis.get("rating") in {"Weak", "Average"}:
        recommendations.append(
            "Restructure the resume with clear sections, bullet points, and role-specific keywords."
        )

    if not recommendations:
        recommendations.append(
            "Resume looks strong. Tailor a version for each job posting to maximize ATS performance."
        )

    return _deduplicate_recommendations(recommendations)


def format_analysis_report(
    candidate_name: str,
    summary: str,
    ats_results: Dict[str, float],
    skills_by_category: Dict[str, List[str]],
    missing_skills: List[str],
    strength_analysis: Dict,
    recommendations: List[str],
    skill_match_percentage: float,
    job_title: str = "Target Role",
) -> str:
    """
    Format a downloadable text report from analysis results.

    Args:
        candidate_name: Display name for the candidate or file.
        summary: Generated resume summary.
        ats_results: ATS scoring dictionary.
        skills_by_category: Categorized skills from resume.
        missing_skills: Missing skills list.
        strength_analysis: Strength analysis dictionary.
        recommendations: List of improvement suggestions.
        skill_match_percentage: Skill match percentage value.
        job_title: Label for the target job description.

    Returns:
        Formatted multi-section text report.
    """
    lines = [
        "=" * 60,
        "AI RESUME ANALYZER & ATS SCORE REPORT",
        "=" * 60,
        "",
        f"Candidate / File: {candidate_name}",
        f"Target Role: {job_title}",
        "",
        "RESUME SUMMARY",
        "-" * 40,
        summary,
        "",
        "ATS ANALYSIS",
        "-" * 40,
        f"ATS Score: {ats_results.get('ats_score', 0):.2f} / 100",
        f"Match Percentage: {ats_results.get('match_percentage', 0):.2f}%",
        f"Skill Match Percentage: {skill_match_percentage:.2f}%",
        f"Cosine Similarity: {ats_results.get('cosine_similarity', 0):.4f}",
        "",
        "STRENGTH RATING",
        "-" * 40,
        f"Rating: {strength_analysis.get('rating', 'N/A')}",
        f"Overall Strength Score: {strength_analysis.get('total_score', 0):.2f} / 100",
        "",
        "SKILLS FOUND",
        "-" * 40,
    ]

    if skills_by_category:
        for category, skills in skills_by_category.items():
            lines.append(f"{category}: {', '.join(skills)}")
    else:
        lines.append("No predefined technical skills detected.")

    lines.extend(
        [
            "",
            "MISSING SKILLS (vs Job Description)",
            "-" * 40,
        ]
    )

    if missing_skills:
        lines.append(", ".join(missing_skills))
    else:
        lines.append("No missing skills detected for the selected job description.")

    lines.extend(
        [
            "",
            "SECTION ANALYSIS",
            "-" * 40,
        ]
    )

    for section, present in strength_analysis.get("sections", {}).items():
        status = "Present" if present else "Missing"
        lines.append(f"{section.title()}: {status}")

    lines.extend(
        [
            "",
            "RECOMMENDATIONS",
            "-" * 40,
        ]
    )

    for index, recommendation in enumerate(recommendations, start=1):
        lines.append(f"{index}. {recommendation}")

    lines.extend(["", "=" * 60, "End of Report", "=" * 60])
    return "\n".join(lines)


def _deduplicate_recommendations(recommendations: List[str]) -> List[str]:
    """Remove duplicate recommendations while preserving order."""
    seen = set()
    unique: List[str] = []
    for item in recommendations:
        key = item.lower().strip()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique
