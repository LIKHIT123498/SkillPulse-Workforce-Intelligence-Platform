"""ETL for Naukri / LinkedIn India job postings filtered for Maharashtra hubs."""

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy.orm import Session

from backend.db.models import District, JobPosting
from .base import DATA_PROCESSED_DIR, download_kaggle_with_cache, normalize_district


def _generate_jobs_fallback(target: Path) -> Path:
    """Create a deterministic Maharashtra-focused starter slice if Kaggle creds are absent."""
    sample_mh = DATA_PROCESSED_DIR / "sample_jobs_maharashtra.csv"
    if sample_mh.exists():
        df = pd.read_csv(sample_mh)
        df.to_csv(target, index=False)
        return target

    rows = [
        {
            "job_title": "EV Battery Pack Design Engineer",
            "company": "Tata AutoComp Systems",
            "location": "Pune, Maharashtra",
            "experience_level": "2-5 years",
            "sector": "EV & Automotive",
            "posted_date": "2026-11-15",
            "raw_skills": "Battery Management System, CAN Bus, Thermal Simulation, MATLAB, SolidWorks, High Voltage Safety",
        },
        {
            "job_title": "CNC & Industrial Robotics Technician",
            "company": "Bajaj Auto Ltd",
            "location": "Chhatrapati Sambhajinagar, Maharashtra",
            "experience_level": "1-3 years",
            "sector": "Advanced Manufacturing",
            "posted_date": "2026-11-18",
            "raw_skills": "CNC Programming, Fanuc Robotics, PLC SCADA, GD&T, AutoCAD, Preventive Maintenance",
        },
        {
            "job_title": "Full Stack Cloud & AI Developer",
            "company": "Persistent Systems",
            "location": "Nagpur, Maharashtra",
            "experience_level": "0-2 years",
            "sector": "IT & Software",
            "posted_date": "2026-11-20",
            "raw_skills": "Python, FastAPI, React, PostgreSQL, Docker, Kubernetes, RAG, LangChain",
        },
        {
            "job_title": "Solar PV & Smart Grid Engineer",
            "company": "Tata Power Renewable",
            "location": "Mumbai, Maharashtra",
            "experience_level": "1-4 years",
            "sector": "Renewable Energy",
            "posted_date": "2026-11-22",
            "raw_skills": "PVsyst, AutoCAD Electrical, Smart Grid, SCADA, Power Electronics, Inverter Sizing",
        },
        {
            "job_title": "Industrial IoT & Automation Engineer",
            "company": "Larsen & Toubro",
            "location": "Thane, Maharashtra",
            "experience_level": "2-4 years",
            "sector": "Electronics & IoT",
            "posted_date": "2026-11-25",
            "raw_skills": "Embedded C, MQTT, Modbus, Siemens PLC, Edge Computing, Python",
        },
        {
            "job_title": "Precision Foundry & Mechatronics Specialist",
            "company": "Kirloskar Oil Engines",
            "location": "Kolhapur, Maharashtra",
            "experience_level": "1-3 years",
            "sector": "Advanced Manufacturing",
            "posted_date": "2026-11-26",
            "raw_skills": "Mechatronics, Hydraulic Systems, CNC Turning, Quality Control, Six Sigma",
        },
        {
            "job_title": "Switchgear & Electrical Testing Engineer",
            "company": "ABB India",
            "location": "Nashik, Maharashtra",
            "experience_level": "0-2 years",
            "sector": "Electrical & Power",
            "posted_date": "2026-11-28",
            "raw_skills": "Switchgear Testing, MATLAB Simulink, ETAP, Relay Coordination, Electrical Safety",
        },
    ]
    with target.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return target


def ingest_jobs(db: Session) -> dict[str, Any]:
    """Download/load Naukri jobs dataset, filter for Maharashtra hubs, and upsert into DB."""
    raw_path = download_kaggle_with_cache(
        dataset_slug="promptcloud/naukri-jobs-dataset",
        expected_filename="naukri_jobs_maharashtra.csv",
        fallback_generator=_generate_jobs_fallback,
    )

    df = pd.read_csv(raw_path)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    district_map = {d.name: d.id for d in db.query(District).all()}
    inserted = 0

    for idx, row in df.iterrows():
        location = str(row.get("location", row.get("job_location", "Pune, Maharashtra")))
        district_name = normalize_district(location) or "Pune"

        raw_skills_str = str(row.get("raw_skills", row.get("key_skills", row.get("skills", ""))))
        raw_skills = [s.strip() for s in raw_skills_str.replace("|", ",").split(",") if s.strip()]

        ext_id = f"naukri-{idx}-{str(row.get('job_title', 'role'))[:30]}"
        exists = db.query(JobPosting).filter(JobPosting.external_id == ext_id).first()
        if exists:
            continue

        posting = JobPosting(
            external_id=ext_id,
            job_title=str(row.get("job_title", row.get("title", "Software Engineer"))),
            company=str(row.get("company", "Maharashtra Industry Partner")),
            location=location,
            district_id=district_map.get(district_name),
            district_name=district_name,
            experience_level=str(row.get("experience_level", row.get("experience", "0-2 years"))),
            sector=str(row.get("sector", row.get("industry", "IT & Software"))),
            posted_date=datetime.now(timezone.utc),
            raw_skills=raw_skills,
            normalized_skills=raw_skills,
            source="naukri",
        )
        db.add(posting)
        inserted += 1

    db.commit()
    return {"jobs_inserted": inserted, "source_file": str(raw_path)}
