"""SQLAlchemy + pgvector models for SkillPulse Labour-Market & Curriculum Intelligence."""

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from .database import Base, IS_POSTGRES

try:
    from pgvector.sqlalchemy import Vector as PgVector
except ImportError:  # pragma: no cover
    PgVector = None


class EmbeddingType(TypeDecorator):
    """Uses native pgvector(384) on PostgreSQL and JSON array on SQLite."""

    impl = JSON
    cache_ok = True

    def __init__(self, dim: int = 384) -> None:
        super().__init__()
        self.dim = dim

    def load_dialect_impl(self, dialect: Any) -> Any:
        if dialect.name == "postgresql" and PgVector is not None and IS_POSTGRES:
            return dialect.type_descriptor(PgVector(self.dim))
        return dialect.type_descriptor(JSON())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class District(Base):
    """Maharashtra 36 districts with macro labour & vocational capacity metrics."""

    __tablename__ = "districts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    division: Mapped[str] = mapped_column(String(80), nullable=False)
    industrial_clusters: Mapped[list[str]] = mapped_column(JSON, default=list)
    msme_count: Mapped[int] = mapped_column(Integer, default=0)
    iti_count: Mapped[int] = mapped_column(Integer, default=0)
    annual_training_seats: Mapped[int] = mapped_column(Integer, default=0)
    youth_unemployment_rate: Mapped[float] = mapped_column(Float, default=0.0)
    lfpr_rate: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    job_postings: Mapped[list["JobPosting"]] = relationship(back_populates="district_rel")
    training_plans: Mapped[list["DistrictTrainingPlan"]] = relationship(back_populates="district_rel")


class ESCOOccupation(Base):
    """Standardized ESCO Occupation taxonomy."""

    __tablename__ = "esco_occupations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    concept_uri: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    preferred_label: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    isco_group: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    embedding: Mapped[Optional[list[float]]] = mapped_column(EmbeddingType(384), nullable=True)


class ESCOSkill(Base):
    """Standardized ESCO Skill & Competence taxonomy with 384-d embeddings."""

    __tablename__ = "esco_skills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    concept_uri: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    preferred_label: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    skill_type: Mapped[str] = mapped_column(String(64), default="skill/competence")
    reuse_level: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    alt_labels: Mapped[list[str]] = mapped_column(JSON, default=list)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    embedding: Mapped[Optional[list[float]]] = mapped_column(EmbeddingType(384), nullable=True)


class JobPosting(Base):
    """Normalized job market demand records (Naukri / LinkedIn India)."""

    __tablename__ = "job_postings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(128), unique=True, nullable=True)
    job_title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    location: Mapped[str] = mapped_column(String(160), nullable=False)
    district_id: Mapped[Optional[int]] = mapped_column(ForeignKey("districts.id"), nullable=True, index=True)
    district_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    experience_level: Mapped[str] = mapped_column(String(64), default="0-2 years")
    sector: Mapped[str] = mapped_column(String(120), default="IT & Software", index=True)
    posted_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    raw_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    normalized_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    source: Mapped[str] = mapped_column(String(64), default="naukri")
    embedding: Mapped[Optional[list[float]]] = mapped_column(EmbeddingType(384), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    district_rel: Mapped[Optional["District"]] = relationship(back_populates="job_postings")


class CourseCurriculum(Base):
    """NCVET NQR Qualification Packs, MSBTE Polytechnic, & University B.Tech syllabi."""

    __tablename__ = "courses_curricula"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    course_code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    provider: Mapped[str] = mapped_column(String(120), default="NCVET/MSBTE")
    nsqf_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    sector: Mapped[str] = mapped_column(String(120), default="Engineering & Technology")
    district_name: Mapped[str] = mapped_column(String(120), default="Pune", index=True)
    annual_intake: Mapped[int] = mapped_column(Integer, default=60)
    last_revised_year: Mapped[int] = mapped_column(Integer, default=2021)
    source_pdf_path: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    extracted_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    required_equipment: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    modules: Mapped[list["CourseModule"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )
    gap_reports: Mapped[list["SkillGapReport"]] = relationship(
        back_populates="course", cascade="all, delete-orphan"
    )


class CourseModule(Base):
    """Structured syllabus modules & learning outcomes parsed from PDFs."""

    __tablename__ = "course_modules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses_curricula.id"), nullable=False, index=True)
    module_code: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    learning_outcomes: Mapped[list[str]] = mapped_column(JSON, default=list)
    topics: Mapped[list[str]] = mapped_column(JSON, default=list)
    hours: Mapped[int] = mapped_column(Integer, default=40)
    embedding: Mapped[Optional[list[float]]] = mapped_column(EmbeddingType(384), nullable=True)

    course: Mapped["CourseCurriculum"] = relationship(back_populates="modules")


class SkillGapReport(Base):
    """Curriculum alignment score, obsolescence classification, and generated COs."""

    __tablename__ = "skill_gap_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses_curricula.id"), nullable=False, index=True)
    district_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    alignment_score: Mapped[float] = mapped_column(Float, nullable=False)
    obsolescence_status: Mapped[str] = mapped_column(String(64), nullable=False)
    demand_velocity: Mapped[float] = mapped_column(Float, default=0.0)
    supply_demand_ratio: Mapped[float] = mapped_column(Float, default=1.0)
    matched_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    missing_skills: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    deprecated_topics: Mapped[list[str]] = mapped_column(JSON, default=list)
    equipment_gaps: Mapped[list[str]] = mapped_column(JSON, default=list)
    generated_cos: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    course: Mapped["CourseCurriculum"] = relationship(back_populates="gap_reports")


class EmployerValidation(Base):
    """Employer portal validations of skill demand weights and lab/equipment gaps."""

    __tablename__ = "employer_validations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    employer_name: Mapped[str] = mapped_column(String(180), nullable=False)
    district_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    sector: Mapped[str] = mapped_column(String(120), nullable=False)
    skill_name: Mapped[str] = mapped_column(String(160), nullable=False, index=True)
    demand_weight_override: Mapped[float] = mapped_column(Float, default=1.0)
    is_critical_shortage: Mapped[bool] = mapped_column(Boolean, default=True)
    equipment_gap_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    validated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class DistrictTrainingPlan(Base):
    """Generated district-level capacity & modernization action plans."""

    __tablename__ = "district_training_plans"
    __table_args__ = (UniqueConstraint("district_name", name="uq_district_plan_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    district_id: Mapped[Optional[int]] = mapped_column(ForeignKey("districts.id"), nullable=True)
    district_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    top_in_demand_roles: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    critical_skill_shortages: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    oversupplied_courses: Mapped[list[str]] = mapped_column(JSON, default=list)
    trainer_recommendations: Mapped[list[str]] = mapped_column(JSON, default=list)
    equipment_recommendations: Mapped[list[str]] = mapped_column(JSON, default=list)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    district_rel: Mapped[Optional["District"]] = relationship(back_populates="training_plans")
