"""End-to-end test suite for SkillPulse SIH 26134 (ETL, NLP/ML, and FastAPI endpoints)."""

import asyncio
import httpx
from fastapi import FastAPI

from backend.api.routes import router
from backend.db.database import SessionLocal
from backend.db.models import CourseCurriculum
from backend.etl.run_all import run_full_etl
from backend.ml_nlp import (
    ESCOVectorIndex,
    HybridSkillExtractor,
    classify_course_obsolescence,
    compute_curriculum_alignment,
    generate_course_outcomes,
)


def test_etl_and_ml_pipeline() -> None:
    etl_res = run_full_etl()
    assert etl_res["status"] == "success"

    db = SessionLocal()
    try:
        ESCOVectorIndex(db).sync_embeddings()
        ext = HybridSkillExtractor(db).extract(
            "Python FastAPI Docker EV Battery Management System CAN Analyzer"
        )
        assert "Python" in ext["skills"]
        assert "CAN Analyzer" in ext["equipment"]

        course = db.query(CourseCurriculum).first()
        assert course is not None

        align = compute_curriculum_alignment(db, course, "Pune")
        assert 0.0 <= align["alignment_score"] <= 100.0
        assert "weighted_skill_coverage_pct" in align["feature_breakdown"]

        obs = classify_course_obsolescence(
            align["alignment_score"],
            course.last_revised_year,
            course.annual_intake,
            15,
            0.72,
        )
        assert obs["obsolescence_status"] in {
            "High Growth / Expand Seats",
            "Needs Curriculum Revision",
            "Oversupplied",
            "Obsolete / Retire",
        }

        cos = generate_course_outcomes(
            course.title, course.sector, "Pune", align["missing_skills"], course.required_equipment
        )
        assert len(cos["generated_cos"]) > 0
    finally:
        db.close()


def test_fastapi_endpoints() -> None:
    app = FastAPI()
    app.include_router(router)

    async def _run() -> None:
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            r_sync = await client.post("/api/etl/sync")
            assert r_sync.status_code == 200

            r_dist = await client.get("/api/districts")
            assert r_dist.status_code == 200
            assert len(r_dist.json()) == 36

            r_plan = await client.get("/api/districts/Pune/plan")
            assert r_plan.status_code == 200
            assert r_plan.json()["district_name"] == "Pune"

            r_mat = await client.get("/api/courses/matrix")
            assert r_mat.status_code == 200
            assert len(r_mat.json()) >= 4

            r_ana = await client.post(
                "/api/syllabus/analyze",
                data={
                    "syllabus_text": "Python FastAPI Docker EV Battery Management System CAN Analyzer",
                    "course_title": "Test EV & Cloud",
                    "district_name": "Pune",
                    "sector": "EV & Automotive",
                },
            )
            assert r_ana.status_code == 200
            assert "alignment_score" in r_ana.json()

            r_val = await client.post(
                "/api/employer/validate",
                json={
                    "employer_name": "Tata AutoComp",
                    "district_name": "Pune",
                    "sector": "EV & Automotive",
                    "skill_name": "Battery Management System",
                    "demand_weight_override": 2.0,
                    "is_critical_shortage": True,
                },
            )
            assert r_val.status_code == 200
            assert r_val.json()["updated_alignment_score"] is not None

    asyncio.run(_run())
