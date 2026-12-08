"""Weighted Curriculum Alignment Engine (TF-IDF/BM25 + Semantic Cosine + Regional Demand Velocity)."""

from collections import Counter
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from backend.db.models import CourseCurriculum, EmployerValidation, JobPosting
from .esco_index import get_embedding


def compute_curriculum_alignment(
    db: Session,
    course: CourseCurriculum,
    district_name: str,
) -> dict[str, Any]:
    """Compute a 0-100 Curriculum Alignment Score with transparent feature breakdown."""
    jobs = (
        db.query(JobPosting)
        .filter(JobPosting.district_name == district_name)
        .all()
    )
    if not jobs:
        jobs = db.query(JobPosting).filter(JobPosting.sector == course.sector).all()
    if not jobs:
        jobs = db.query(JobPosting).all()

    employer_overrides = {
        ev.skill_name.lower(): ev.demand_weight_override
        for ev in db.query(EmployerValidation)
        .filter(EmployerValidation.district_name == district_name)
        .all()
    }

    skill_freq: Counter[str] = Counter()
    for job in jobs:
        for s in job.normalized_skills or job.raw_skills or []:
            skill_freq[s.strip()] += 1

    total_mentions = sum(skill_freq.values()) or 1
    course_skills_lower = {s.lower() for s in (course.extracted_skills or [])}

    weighted_matched = 0.0
    weighted_total = 0.0
    matched_skills: list[str] = []
    missing_skills: list[dict[str, Any]] = []

    for skill, count in skill_freq.most_common(25):
        base_weight = count / total_mentions
        override = employer_overrides.get(skill.lower(), 1.0)
        weight = base_weight * override
        weighted_total += weight

        if skill.lower() in course_skills_lower:
            weighted_matched += weight
            matched_skills.append(skill)
        else:
            missing_skills.append(
                {
                    "skill": skill,
                    "job_mentions": count,
                    "demand_share_pct": round((count / max(len(jobs), 1)) * 100, 1),
                    "employer_weight": override,
                }
            )

    coverage_score = (weighted_matched / weighted_total) * 100 if weighted_total > 0 else 50.0

    course_doc = " ".join(course.extracted_skills or [course.title])
    market_doc = " ".join(skill_freq.keys()) or course.sector
    tfidf_sim = 0.0
    if course_doc.strip() and market_doc.strip():
        vec = TfidfVectorizer().fit_transform([course_doc, market_doc])
        tfidf_sim = float(cosine_similarity(vec[0:1], vec[1:2])[0][0])

    c_emb = np.array(get_embedding(course_doc), dtype=np.float32)
    m_emb = np.array(get_embedding(market_doc), dtype=np.float32)
    denom = (np.linalg.norm(c_emb) * np.linalg.norm(m_emb)) or 1.0
    semantic_sim = float(np.dot(c_emb, m_emb) / denom)

    alignment_score = round(
        min(100.0, max(0.0, 0.55 * coverage_score + 0.20 * (tfidf_sim * 100) + 0.25 * (max(0.0, semantic_sim) * 100))),
        2,
    )

    return {
        "alignment_score": alignment_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills[:10],
        "feature_breakdown": {
            "weighted_skill_coverage_pct": round(coverage_score, 2),
            "tfidf_similarity_pct": round(tfidf_sim * 100, 2),
            "semantic_similarity_pct": round(max(0.0, semantic_sim) * 100, 2),
            "local_jobs_analyzed": len(jobs),
            "employer_overrides_applied": len(employer_overrides),
        },
    }
