"""ETL for NCVET NQR Qualification Packs & MSBTE/B.Tech syllabi."""

from pathlib import Path
from typing import Any

from pypdf import PdfReader
from sqlalchemy.orm import Session

from backend.db.models import CourseCurriculum, CourseModule


def parse_syllabus_pdf_text(pdf_path: Path) -> str:
    """Extract raw text from a syllabus PDF using pypdf."""
    reader = PdfReader(str(pdf_path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def ingest_curricula(db: Session) -> dict[str, Any]:
    """Seed representative NCVET NQR & MSBTE/B.Tech Maharashtra curricula."""
    starter_courses = [
        {
            "course_code": "MSBTE-CO5I",
            "title": "Diploma in Computer Engineering (Cloud & AI Track)",
            "provider": "MSBTE",
            "nsqf_level": 5,
            "sector": "IT & Software",
            "district_name": "Pune",
            "annual_intake": 180,
            "last_revised_year": 2019,
            "extracted_skills": ["Python", "SQL", "HTML", "CSS", "Java", "C++"],
            "required_equipment": ["Desktop Workstations", "Local Linux Server"],
            "modules": [
                ("CO5I-1", "Programming in Python & Java", ["Write OOP programs"], ["Python", "Java"], 60),
                ("CO5I-2", "Database Management Systems", ["Design relational schemas"], ["SQL", "Normalization"], 50),
            ],
        },
        {
            "course_code": "NQR-ASC-Q8401",
            "title": "EV Service & Battery Assembly Technician",
            "provider": "NCVET / ASDC",
            "nsqf_level": 4,
            "sector": "EV & Automotive",
            "district_name": "Pune",
            "annual_intake": 120,
            "last_revised_year": 2023,
            "extracted_skills": ["Battery Management System", "High Voltage Safety", "CAN Bus"],
            "required_equipment": ["EV Battery Test Bench", "CAN Analyzer", "Insulated HV Tools"],
            "modules": [
                ("NOS-8401", "EV Battery Pack Diagnostics", ["Test Li-ion cells & BMS"], ["BMS", "CAN Bus"], 80),
            ],
        },
        {
            "course_code": "ITI-FITTER-CNC",
            "title": "ITI Fitter & Conventional Machining",
            "provider": "DVET Maharashtra",
            "nsqf_level": 4,
            "sector": "Advanced Manufacturing",
            "district_name": "Chhatrapati Sambhajinagar",
            "annual_intake": 240,
            "last_revised_year": 2016,
            "extracted_skills": ["Lathe Operation", "Filing", "Blueprint Reading"],
            "required_equipment": ["Manual Lathe", "Vernier Calipers"],
            "modules": [
                ("FIT-101", "Manual Fitting & Turning", ["Operate manual lathe"], ["Lathe Operation"], 120),
            ],
        },
        {
            "course_code": "BTECH-CSE-2020",
            "title": "B.Tech Computer Science & Engineering",
            "provider": "SPPU / BATU",
            "nsqf_level": 6,
            "sector": "IT & Software",
            "district_name": "Nagpur",
            "annual_intake": 300,
            "last_revised_year": 2020,
            "extracted_skills": ["Python", "Data Structures", "PostgreSQL", "React"],
            "required_equipment": ["Cloud Lab Credits", "GPU Workstation"],
            "modules": [
                ("CS301", "Database & Web Systems", ["Build full-stack apps"], ["PostgreSQL", "React"], 60),
            ],
        },
    ]

    inserted = 0
    for c in starter_courses:
        if db.query(CourseCurriculum).filter(CourseCurriculum.course_code == c["course_code"]).first():
            continue
        course = CourseCurriculum(
            course_code=c["course_code"],
            title=c["title"],
            provider=c["provider"],
            nsqf_level=c["nsqf_level"],
            sector=c["sector"],
            district_name=c["district_name"],
            annual_intake=c["annual_intake"],
            last_revised_year=c["last_revised_year"],
            extracted_skills=c["extracted_skills"],
            required_equipment=c["required_equipment"],
        )
        db.add(course)
        db.flush()

        for m_code, m_title, outcomes, topics, hours in c["modules"]:
            db.add(
                CourseModule(
                    course_id=course.id,
                    module_code=m_code,
                    title=m_title,
                    learning_outcomes=outcomes,
                    topics=topics,
                    hours=hours,
                )
            )
        inserted += 1

    db.commit()
    return {"courses_inserted": inserted}
