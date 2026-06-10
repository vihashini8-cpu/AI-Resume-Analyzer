"""
Core resume analysis engine: skill extraction, ATS scoring, and strength evaluation.
"""

import re
from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from models.skills_database import (
    ALL_SKILLS,
    MEASURABLE_PATTERNS,
    SECTION_KEYWORDS,
    SKILL_ALIASES,
    SKILLS_BY_CATEGORY,
)


def extract_skills(text: str) -> Dict[str, List[str]]:
    """
    Detect technical skills in resume text grouped by category.

    Args:
        text: Raw resume text.

    Returns:
        Dictionary mapping category names to lists of matched skills.
    """
    normalized_text = text.lower()
    found_skills: Dict[str, set] = {category: set() for category in SKILLS_BY_CATEGORY}

    for skill in ALL_SKILLS:
        pattern = _build_skill_pattern(skill)
        if re.search(pattern, normalized_text, flags=re.IGNORECASE):
            category = _get_skill_category(skill)
            found_skills[category].add(skill)

    for alias, canonical in SKILL_ALIASES.items():
        alias_pattern = r"\b" + re.escape(alias) + r"\b"
        if re.search(alias_pattern, normalized_text, flags=re.IGNORECASE):
            category = _get_skill_category(canonical)
            found_skills[category].add(canonical)

    return {
        category: sorted(skills)
        for category, skills in found_skills.items()
        if skills
    }


def get_all_found_skills(skills_by_category: Dict[str, List[str]]) -> List[str]:
    """Flatten categorized skills into a single sorted list."""
    all_skills = set()
    for skills in skills_by_category.values():
        all_skills.update(skills)
    return sorted(all_skills)


def analyze_job_description(job_description: str) -> Dict[str, List[str]]:
    """
    Extract required skills from a job description.

    Args:
        job_description: Job description text.

    Returns:
        Categorized skills found in the job description.
    """
    return extract_skills(job_description)


def find_missing_skills(
    resume_skills: List[str],
    job_skills: List[str],
) -> List[str]:
    """
    Identify skills present in the job description but missing from the resume.

    Args:
        resume_skills: Skills detected in the resume.
        job_skills: Skills detected in the job description.

    Returns:
        Sorted list of missing skills.
    """
    resume_set = {skill.lower() for skill in resume_skills}
    missing = [
        skill
        for skill in job_skills
        if skill.lower() not in resume_set
    ]
    return sorted(set(missing), key=str.lower)


def compute_ats_score(
    resume_text: str,
    job_description: str,
) -> Dict[str, float]:
    """
    Predict ATS compatibility using TF-IDF vectorization and cosine similarity.

    Args:
        resume_text: Extracted resume text.
        job_description: Target job description text.

    Returns:
        Dictionary with ATS score (0-100), match percentage, and raw similarity.
    """
    if not resume_text.strip() or not job_description.strip():
        return {
            "ats_score": 0.0,
            "match_percentage": 0.0,
            "cosine_similarity": 0.0,
        }

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True,
    )

    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    except ValueError:
        similarity = 0.0

    similarity = float(np.clip(similarity, 0.0, 1.0))
    ats_score = round(similarity * 100, 2)
    match_percentage = ats_score

    return {
        "ats_score": ats_score,
        "match_percentage": match_percentage,
        "cosine_similarity": round(similarity, 4),
    }


def compute_skill_match_percentage(
    resume_skills: List[str],
    job_skills: List[str],
) -> float:
    """
    Calculate percentage of job-required skills found in the resume.

    Args:
        resume_skills: Skills detected in the resume.
        job_skills: Skills detected in the job description.

    Returns:
        Skill match percentage between 0 and 100.
    """
    if not job_skills:
        return 100.0 if resume_skills else 0.0

    resume_set = {skill.lower() for skill in resume_skills}
    matched = sum(1 for skill in job_skills if skill.lower() in resume_set)
    return round((matched / len(set(job_skills))) * 100, 2)


def analyze_resume_strength(
    resume_text: str,
    skills_by_category: Dict[str, List[str]],
    job_skills: Optional[List[str]] = None,
) -> Dict:
    """
    Evaluate resume structure, content quality, and overall strength.

    Args:
        resume_text: Extracted resume text.
        skills_by_category: Categorized skills found in the resume.
        job_skills: Optional job skills for coverage calculation.

    Returns:
        Strength analysis with rating, section flags, and component scores.
    """
    lower_text = resume_text.lower()
    all_skills = get_all_found_skills(skills_by_category)

    sections = {
        section: _has_section(lower_text, keywords)
        for section, keywords in SECTION_KEYWORDS.items()
    }

    has_measurable = any(
        re.search(pattern, resume_text, flags=re.IGNORECASE)
        for pattern in MEASURABLE_PATTERNS
    )

    skill_count = len(all_skills)
    skills_score = min(skill_count / 12, 1.0) * 25

    section_score = (sum(sections.values()) / len(sections)) * 35

    coverage_score = 0.0
    if job_skills:
        coverage_score = (compute_skill_match_percentage(all_skills, job_skills) / 100) * 25
    else:
        coverage_score = min(skill_count / 10, 1.0) * 25

    measurable_score = 15.0 if has_measurable else 0.0

    total_score = skills_score + section_score + coverage_score + measurable_score
    rating = _score_to_rating(total_score)

    return {
        "rating": rating,
        "total_score": round(total_score, 2),
        "skills_count": skill_count,
        "sections": sections,
        "has_measurable_achievements": has_measurable,
        "component_scores": {
            "skills": round(skills_score, 2),
            "sections": round(section_score, 2),
            "coverage": round(coverage_score, 2),
            "measurable_achievements": round(measurable_score, 2),
        },
    }


def generate_resume_summary(
    resume_text: str,
    skills_by_category: Dict[str, List[str]],
) -> str:
    """
    Generate a concise professional summary from resume content.

    Args:
        resume_text: Extracted resume text.
        skills_by_category: Categorized skills found in the resume.

    Returns:
        Human-readable resume summary paragraph.
    """
    all_skills = get_all_found_skills(skills_by_category)
    lines = [line.strip() for line in resume_text.splitlines() if line.strip()]

    headline = lines[0] if lines else "Professional Candidate"
    if len(headline) > 80:
        headline = headline[:77] + "..."

    top_categories = [
        category
        for category, skills in skills_by_category.items()
        if skills
    ][:3]

    skill_preview = ", ".join(all_skills[:8]) if all_skills else "limited technical keywords"
    category_text = ", ".join(top_categories) if top_categories else "general professional areas"

    word_count = len(resume_text.split())
    section_count = sum(
        1
        for keywords in SECTION_KEYWORDS.values()
        if _has_section(resume_text.lower(), keywords)
    )

    summary = (
        f"{headline} presents a resume with approximately {word_count} words "
        f"and {section_count} core sections detected. "
        f"Primary expertise areas include {category_text}. "
        f"Key skills identified: {skill_preview}."
    )
    return summary


def _build_skill_pattern(skill: str) -> str:
    """Build regex pattern for skill matching with word boundaries."""
    escaped = re.escape(skill.lower())
    escaped = escaped.replace(r"\ ", r"[\s\-]?")
    escaped = escaped.replace(r"\+\+", r"\+\+")
    escaped = escaped.replace(r"\#", r"\#")
    return r"(?<![a-z0-9])" + escaped + r"(?![a-z0-9])"


def _get_skill_category(skill: str) -> str:
    """Return the category name for a given skill."""
    for category, skills in SKILLS_BY_CATEGORY.items():
        if skill in skills:
            return category
    return "Other"


def _has_section(text: str, keywords: List[str]) -> bool:
    """Check whether any section keyword appears in the text."""
    return any(keyword in text for keyword in keywords)


def _score_to_rating(score: float) -> str:
    """Convert numeric strength score to categorical rating."""
    if score >= 80:
        return "Excellent"
    if score >= 60:
        return "Strong"
    if score >= 40:
        return "Average"
    return "Weak"
