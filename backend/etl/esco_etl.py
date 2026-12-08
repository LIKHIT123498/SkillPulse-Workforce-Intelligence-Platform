"""ETL for ESCO (European Skills, Competences, Qualifications and Occupations) taxonomy."""

import csv
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy.orm import Session

from backend.db.models import ESCOOccupation, ESCOSkill
from .base import DATA_RAW_DIR


def _ensure_esco_starter_files() -> tuple[Path, Path]:
    """Create deterministic ESCO starter CSVs in data/raw/ if full ESCO dump is absent."""
    skills_path = DATA_RAW_DIR / "skills_en.csv"
    occ_path = DATA_RAW_DIR / "occupations_en.csv"

    if not skills_path.exists():
        skills_rows = [
            ("http://data.europa.eu/esco/skill/1", "Python", "skill/competence", "transversal", "Python programming|Python 3", "Write and maintain Python software."),
            ("http://data.europa.eu/esco/skill/2", "FastAPI", "knowledge", "sector-specific", "FastAPI framework", "Build RESTful APIs using FastAPI."),
            ("http://data.europa.eu/esco/skill/3", "React", "knowledge", "sector-specific", "React.js|ReactJS", "Develop component-based web UIs with React."),
            ("http://data.europa.eu/esco/skill/4", "PostgreSQL", "knowledge", "sector-specific", "Postgres|pgvector", "Manage relational and vector databases in PostgreSQL."),
            ("http://data.europa.eu/esco/skill/5", "Docker", "knowledge", "sector-specific", "Docker containers", "Containerize applications with Docker."),
            ("http://data.europa.eu/esco/skill/6", "Kubernetes", "knowledge", "sector-specific", "K8s", "Orchestrate containerized workloads."),
            ("http://data.europa.eu/esco/skill/7", "Battery Management System", "skill/competence", "sector-specific", "BMS|EV Battery", "Design and test EV battery management systems."),
            ("http://data.europa.eu/esco/skill/8", "CAN Bus", "knowledge", "sector-specific", "Controller Area Network", "Configure automotive CAN Bus communication."),
            ("http://data.europa.eu/esco/skill/9", "CNC Programming", "skill/competence", "sector-specific", "CNC Turning|CNC Milling", "Program CNC machines for precision manufacturing."),
            ("http://data.europa.eu/esco/skill/10", "PLC SCADA", "skill/competence", "sector-specific", "Siemens PLC|SCADA", "Program PLC and SCADA industrial automation systems."),
            ("http://data.europa.eu/esco/skill/11", "PVsyst", "knowledge", "sector-specific", "Solar PV Simulation", "Simulate solar photovoltaic system yields."),
            ("http://data.europa.eu/esco/skill/12", "Embedded C", "knowledge", "sector-specific", "Embedded Systems C", "Develop firmware in Embedded C for microcontrollers."),
            ("http://data.europa.eu/esco/skill/13", "LangChain", "knowledge", "sector-specific", "RAG|LLM Orchestration", "Build retrieval-augmented generation pipelines."),
            ("http://data.europa.eu/esco/skill/14", "MATLAB Simulink", "knowledge", "sector-specific", "MATLAB|Simulink", "Model and simulate engineering systems."),
            ("http://data.europa.eu/esco/skill/15", "SolidWorks", "knowledge", "sector-specific", "CAD|3D CAD", "Create 3D mechanical CAD models."),
        ]
        with skills_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["conceptUri", "preferredLabel", "skillType", "reuseLevel", "altLabels", "description"])
            writer.writerows(skills_rows)

    if not occ_path.exists():
        occ_rows = [
            ("http://data.europa.eu/esco/occupation/1", "Software developer", "2512", "Design, develop, and maintain software applications."),
            ("http://data.europa.eu/esco/occupation/2", "Electric vehicle systems engineer", "2141", "Design EV powertrain and battery systems."),
            ("http://data.europa.eu/esco/occupation/3", "Industrial automation technician", "3115", "Operate and maintain PLC, CNC, and robotic systems."),
            ("http://data.europa.eu/esco/occupation/4", "Renewable energy engineer", "2149", "Design and commission solar PV and smart grid systems."),
        ]
        with occ_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["conceptUri", "preferredLabel", "iscoGroup", "description"])
            writer.writerows(occ_rows)

    return skills_path, occ_path


def ingest_esco(db: Session) -> dict[str, Any]:
    """Load ESCO skills and occupations CSVs into PostgreSQL/SQLite."""
    skills_path, occ_path = _ensure_esco_starter_files()

    skills_df = pd.read_csv(skills_path)
    skills_inserted = 0
    for _, row in skills_df.iterrows():
        uri = str(row["conceptUri"])
        if db.query(ESCOSkill).filter(ESCOSkill.concept_uri == uri).first():
            continue
        alt_raw = str(row.get("altLabels", ""))
        alt_labels = [a.strip() for a in alt_raw.split("|") if a.strip() and a.strip() != "nan"]
        db.add(
            ESCOSkill(
                concept_uri=uri,
                preferred_label=str(row["preferredLabel"]),
                skill_type=str(row.get("skillType", "skill/competence")),
                reuse_level=str(row.get("reuseLevel", "sector-specific")),
                alt_labels=alt_labels,
                description=str(row.get("description", "")),
            )
        )
        skills_inserted += 1

    occ_df = pd.read_csv(occ_path)
    occ_inserted = 0
    for _, row in occ_df.iterrows():
        uri = str(row["conceptUri"])
        if db.query(ESCOOccupation).filter(ESCOOccupation.concept_uri == uri).first():
            continue
        db.add(
            ESCOOccupation(
                concept_uri=uri,
                preferred_label=str(row["preferredLabel"]),
                isco_group=str(row.get("iscoGroup", "")),
                description=str(row.get("description", "")),
            )
        )
        occ_inserted += 1

    db.commit()
    return {"esco_skills_inserted": skills_inserted, "esco_occupations_inserted": occ_inserted}
