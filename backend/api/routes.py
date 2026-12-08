"""FastAPI routes for SkillPulse Labour-Market Intelligence & Curriculum Alignment."""

from collections import Counter
import io
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy.orm import Session

from backend.db.database import get_db
from backend.db.models import (
    CourseCurriculum,
    District,
    EmployerValidation,
    JobPosting,
)
from backend.etl.run_all import run_full_etl
from backend.ml_nlp import (
    ESCOVectorIndex,
    HybridSkillExtractor,
    classify_course_obsolescence,
    compute_curriculum_alignment,
    generate_course_outcomes,
)
from .schemas import (
    CourseMatrixItem,
    DistrictPlanResponse,
    DistrictSummary,
    ETLSyncResponse,
    EmployerValidateRequest,
    EmployerValidateResponse,
    SyllabusAnalyzeResponse,
)

router = APIRouter(prefix="/api", tags=["SkillPulse Intelligence"])


@router.post("/etl/sync", response_model=ETLSyncResponse)
def sync_etl_and_embeddings(db: Session = Depends(get_db)) -> ETLSyncResponse:
    """Trigger full dataset ingestion and ESCO embedding synchronization."""
    etl_res = run_full_etl()
    synced = ESCOVectorIndex(db).sync_embeddings()
    return ETLSyncResponse(
        status=etl_res["status"],
        districts_inserted=etl_res["districts_inserted"],
        esco_skills_inserted=etl_res["esco_skills_inserted"],
        esco_occupations_inserted=etl_res["esco_occupations_inserted"],
        jobs_inserted=etl_res["jobs_inserted"],
        courses_inserted=etl_res["courses_inserted"],
        embeddings_synced=synced,
    )


@router.get("/districts", response_model=list[DistrictSummary])
def list_districts(db: Session = Depends(get_db)) -> list[DistrictSummary]:
    """List all 36 Maharashtra districts with macro labour & job demand metrics."""
    districts = db.query(District).order_by(District.name).all()
    job_counts = Counter(j.district_name for j in db.query(JobPosting.district_name).all())
    return [
        DistrictSummary(
            name=d.name,
            division=d.division,
            industrial_clusters=d.industrial_clusters or [],
            msme_count=d.msme_count,
            iti_count=d.iti_count,
            annual_training_seats=d.annual_training_seats,
            youth_unemployment_rate=d.youth_unemployment_rate,
            lfpr_rate=d.lfpr_rate,
            active_job_postings=job_counts.get(d.name, 0),
        )
        for d in districts
    ]


@router.get("/districts/{district_name}/plan", response_model=DistrictPlanResponse)
def get_district_plan(district_name: str, db: Session = Depends(get_db)) -> DistrictPlanResponse:
    """Generate a district-level capacity & curriculum modernization plan."""
    district = db.query(District).filter(District.name.ilike(district_name)).first()
    if not district:
        raise HTTPException(status_code=404, detail=f"District '{district_name}' not found")

    jobs = db.query(JobPosting).filter(JobPosting.district_name == district.name).all()
    if not jobs:
        jobs = db.query(JobPosting).all()

    role_counts = Counter(j.job_title for j in jobs)
    skill_counts = Counter(s for j in jobs for s in (j.normalized_skills or j.raw_skills or []))

    courses = db.query(CourseCurriculum).filter(CourseCurriculum.district_name == district.name).all()
    if not courses:
        courses = db.query(CourseCurriculum).all()

    oversupplied = []
    for c in courses:
        align = compute_curriculum_alignment(db, c, district.name)
        obs = classify_course_obsolescence(
            align["alignment_score"], c.last_revised_year, c.annual_intake, len(jobs), 0.5
        )
        if obs["obsolescence_status"] in ("Oversupplied", "Obsolete / Retire"):
            oversupplied.append(f"{c.course_code}: {c.title} ({obs['obsolescence_status']})")

    top_roles = [{"role": r, "openings": cnt} for r, cnt in role_counts.most_common(5)]
    shortages = [{"skill": s, "mentions": cnt} for s, cnt in skill_counts.most_common(6)]

    return DistrictPlanResponse(
        district_name=district.name,
        division=district.division,
        industrial_clusters=district.industrial_clusters or [],
        annual_training_seats=district.annual_training_seats,
        active_job_postings=len(jobs),
        top_in_demand_roles=top_roles,
        critical_skill_shortages=shortages,
        oversupplied_courses=oversupplied,
        trainer_recommendations=[
            f"Launch Industry-4.0 & {s['skill']} FDP for {district.iti_count} ITIs in {district.name}"
            for s in shortages[:3]
        ],
        equipment_recommendations=[
            "Upgrade ITI/Polytechnic labs with EV Battery Test Bench, PLC/SCADA Kits, and Cloud GPU Sandboxes"
        ],
    )


@router.get("/courses/matrix", response_model=list[CourseMatrixItem])
def get_courses_matrix(db: Session = Depends(get_db)) -> list[CourseMatrixItem]:
    """Return all courses with alignment scores & obsolescence status for the quadrant matrix."""
    courses = db.query(CourseCurriculum).all()
    items: list[CourseMatrixItem] = []
    for c in courses:
        jobs_count = db.query(JobPosting).filter(JobPosting.district_name == c.district_name).count() or 5
        align = compute_curriculum_alignment(db, c, c.district_name)
        velocity = 0.78 if c.sector in ("EV & Automotive", "IT & Software", "Renewable Energy") else 0.35
        obs = classify_course_obsolescence(
            align["alignment_score"], c.last_revised_year, c.annual_intake, jobs_count, velocity
        )
        items.append(
            CourseMatrixItem(
                course_code=c.course_code,
                title=c.title,
                provider=c.provider,
                sector=c.sector,
                district_name=c.district_name,
                annual_intake=c.annual_intake,
                last_revised_year=c.last_revised_year,
                alignment_score=align["alignment_score"],
                obsolescence_status=obs["obsolescence_status"],
                demand_velocity=obs["features"]["demand_velocity"],
                supply_demand_ratio=obs["features"]["supply_demand_ratio"],
            )
        )
    return items


@router.post("/syllabus/analyze", response_model=SyllabusAnalyzeResponse)
async def analyze_syllabus_pdf(
    file: Optional[UploadFile] = File(None),
    syllabus_text: Optional[str] = Form(None),
    course_title: str = Form("Uploaded NQR/MSBTE Syllabus"),
    district_name: str = Form("Pune"),
    sector: str = Form("IT & Software"),
    last_revised_year: int = Form(2020),
    annual_intake: int = Form(120),
    db: Session = Depends(get_db),
) -> SyllabusAnalyzeResponse:
    """Parse an uploaded syllabus PDF (or raw text) and run live gap analysis."""
    extracted_text = syllabus_text or ""
    if file is not None:
        raw_bytes = await file.read()
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            extracted_text = "\n".join(p.extract_text() or "" for p in reader.pages)
        except Exception:
            extracted_text = raw_bytes.decode("utf-8", errors="ignore")

    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="Provide either a readable syllabus PDF or syllabus_text.")

    extractor = HybridSkillExtractor(db)
    ext = extractor.extract(extracted_text, use_semantic=True)

    temp_course = CourseCurriculum(
        course_code="TEMP-UPLOAD",
        title=course_title,
        sector=sector,
        district_name=district_name,
        annual_intake=annual_intake,
        last_revised_year=last_revised_year,
        extracted_skills=ext["skills"],
        required_equipment=ext["equipment"],
    )

    align = compute_curriculum_alignment(db, temp_course, district_name)
    jobs_count = db.query(JobPosting).filter(JobPosting.district_name == district_name).count() or 5
    obs = classify_course_obsolescence(
        align["alignment_score"], last_revised_year, annual_intake, jobs_count, 0.70
    )
    cos = generate_course_outcomes(
        course_title, sector, district_name, align["missing_skills"], ext["equipment"]
    )

    return SyllabusAnalyzeResponse(
        course_title=course_title,
        district_name=district_name,
        sector=sector,
        extracted_skills=ext["skills"],
        extracted_equipment=ext["equipment"],
        alignment_score=align["alignment_score"],
        feature_breakdown=align["feature_breakdown"],
        obsolescence_status=obs["obsolescence_status"],
        obsolescence_confidence=obs["confidence"],
        obsolescence_features=obs["features"],
        matched_skills=align["matched_skills"],
        missing_skills=align["missing_skills"],
        generated_cos=cos["generated_cos"],
        equipment_gaps=cos["equipment_gaps"],
        trainer_upskilling_modules=cos["trainer_upskilling_modules"],
    )


@router.post("/employer/validate", response_model=EmployerValidateResponse)
def validate_employer_demand(
    payload: EmployerValidateRequest,
    db: Session = Depends(get_db),
) -> EmployerValidateResponse:
    """Persist employer skill weight & equipment gap, then recalculate alignment score."""
    validation = EmployerValidation(
        employer_name=payload.employer_name,
        district_name=payload.district_name,
        sector=payload.sector,
        skill_name=payload.skill_name,
        demand_weight_override=payload.demand_weight_override,
        is_critical_shortage=payload.is_critical_shortage,
        equipment_gap_note=payload.equipment_gap_note,
    )
    db.add(validation)
    db.commit()
    db.refresh(validation)

    course = None
    if payload.course_code:
        course = db.query(CourseCurriculum).filter(CourseCurriculum.course_code == payload.course_code).first()
    if course is None:
        course = db.query(CourseCurriculum).filter(CourseCurriculum.district_name == payload.district_name).first()

    updated_score = None
    breakdown = None
    updated_code = None
    if course is not None:
        align = compute_curriculum_alignment(db, course, payload.district_name)
        updated_score = align["alignment_score"]
        breakdown = align["feature_breakdown"]
        updated_code = course.course_code

    return EmployerValidateResponse(
        validation_id=validation.id,
        employer_name=validation.employer_name,
        district_name=validation.district_name,
        skill_name=validation.skill_name,
        demand_weight_override=validation.demand_weight_override,
        updated_course_code=updated_code,
        updated_alignment_score=updated_score,
        feature_breakdown=breakdown,
    )
