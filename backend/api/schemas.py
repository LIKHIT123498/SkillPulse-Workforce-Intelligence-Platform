"""Pydantic v2 request and response schemas for SkillPulse API."""

from typing import Any, Optional
from pydantic import BaseModel, Field


class ETLSyncResponse(BaseModel):
    status: str
    districts_inserted: int
    esco_skills_inserted: int
    esco_occupations_inserted: int
    jobs_inserted: int
    courses_inserted: int
    embeddings_synced: int


class DistrictSummary(BaseModel):
    name: str
    division: str
    industrial_clusters: list[str]
    msme_count: int
    iti_count: int
    annual_training_seats: int
    youth_unemployment_rate: float
    lfpr_rate: float
    active_job_postings: int = 0


class DistrictPlanResponse(BaseModel):
    district_name: str
    division: str
    industrial_clusters: list[str]
    annual_training_seats: int
    active_job_postings: int
    top_in_demand_roles: list[dict[str, Any]]
    critical_skill_shortages: list[dict[str, Any]]
    oversupplied_courses: list[str]
    trainer_recommendations: list[str]
    equipment_recommendations: list[str]


class SyllabusAnalyzeResponse(BaseModel):
    course_title: str
    district_name: str
    sector: str
    extracted_skills: list[str]
    extracted_equipment: list[str]
    alignment_score: float
    feature_breakdown: dict[str, Any]
    obsolescence_status: str
    obsolescence_confidence: float
    obsolescence_features: dict[str, Any]
    matched_skills: list[str]
    missing_skills: list[dict[str, Any]]
    generated_cos: list[dict[str, Any]]
    equipment_gaps: list[str]
    trainer_upskilling_modules: list[str]


class CourseMatrixItem(BaseModel):
    course_code: str
    title: str
    provider: str
    sector: str
    district_name: str
    annual_intake: int
    last_revised_year: int
    alignment_score: float
    obsolescence_status: str
    demand_velocity: float
    supply_demand_ratio: float


class EmployerValidateRequest(BaseModel):
    employer_name: str = Field(..., min_length=2)
    district_name: str = Field(..., min_length=2)
    sector: str = Field(..., min_length=2)
    skill_name: str = Field(..., min_length=1)
    demand_weight_override: float = Field(1.5, ge=0.1, le=5.0)
    is_critical_shortage: bool = True
    equipment_gap_note: Optional[str] = None
    course_code: Optional[str] = None


class EmployerValidateResponse(BaseModel):
    validation_id: int
    employer_name: str
    district_name: str
    skill_name: str
    demand_weight_override: float
    updated_course_code: Optional[str] = None
    updated_alignment_score: Optional[float] = None
    feature_breakdown: Optional[dict[str, Any]] = None
