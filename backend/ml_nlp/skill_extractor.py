"""Hybrid NLP Skill & Equipment Extractor (spaCy PhraseMatcher + ESCO Semantic + CSE/Vocational)."""

import logging
import re
from typing import Any, Optional

from sqlalchemy.orm import Session

from backend.db.models import ESCOSkill
from .esco_index import ESCOVectorIndex

logger = logging.getLogger(__name__)

CSE_TECH_STACK = [
    "Python", "FastAPI", "React", "PostgreSQL", "pgvector", "Docker", "Kubernetes",
    "LangChain", "RAG", "SQL", "Java", "C++", "TypeScript", "Node.js", "AWS",
    "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Git", "REST API",
]

MAHARASHTRA_VOCATIONAL_SKILLS = [
    "Battery Management System", "CAN Bus", "High Voltage Safety", "Thermal Simulation",
    "CNC Programming", "Fanuc Robotics", "PLC SCADA", "Siemens PLC", "GD&T", "AutoCAD",
    "PVsyst", "Smart Grid", "Power Electronics", "Embedded C", "MQTT", "Modbus",
    "Mechatronics", "Hydraulic Systems", "Switchgear Testing", "ETAP", "MATLAB Simulink",
    "SolidWorks", "Six Sigma", "Patient Care", "Clinical Diagnostics", "Telemedicine",
]

EQUIPMENT_KEYWORDS = [
    "EV Battery Test Bench", "CAN Analyzer", "Insulated HV Tools", "CNC Turning Center",
    "5-Axis CNC", "Siemens S7-1200 PLC", "SCADA Workstation", "Solar PV Training Rig",
    "Oscilloscope", "Multimeter", "GPU Workstation", "Cloud Lab Credits",
    "Hydraulic Trainer Kit", "Fanuc Robotic Arm", "Manual Lathe", "Vernier Calipers",
]


class HybridSkillExtractor:
    """Extracts technical/vocational skills and lab equipment from text."""

    def __init__(self, db: Optional[Session] = None) -> None:
        self.db = db
        self.vector_index = ESCOVectorIndex(db) if db is not None else None
        self.canonical_skills = self._load_canonical_skills()
        self._nlp = None
        self._matcher = None
        self._init_spacy_matcher()

    def _load_canonical_skills(self) -> list[str]:
        skills = set(CSE_TECH_STACK + MAHARASHTRA_VOCATIONAL_SKILLS)
        if self.db is not None:
            for row in self.db.query(ESCOSkill).all():
                skills.add(row.preferred_label)
                for alt in row.alt_labels or []:
                    skills.add(alt)
        return sorted(skills)

    def _init_spacy_matcher(self) -> None:
        try:
            import spacy
            from spacy.matcher import PhraseMatcher

            self._nlp = spacy.blank("en")
            self._matcher = PhraseMatcher(self._nlp.vocab, attr="LOWER")
            patterns = [self._nlp.make_doc(s) for s in self.canonical_skills]
            self._matcher.add("SKILLS", patterns)
            eq_patterns = [self._nlp.make_doc(e) for e in EQUIPMENT_KEYWORDS]
            self._matcher.add("EQUIPMENT", eq_patterns)
        except Exception as exc:
            logger.warning("spaCy PhraseMatcher unavailable (%s); using regex fallback.", exc)
            self._nlp = None
            self._matcher = None

    def extract(self, text: str, use_semantic: bool = True) -> dict[str, Any]:
        """Extract matched skills, semantic ESCO skills, and equipment/tools."""
        if not text or not text.strip():
            return {"skills": [], "equipment": [], "semantic_matches": []}

        matched_skills: set[str] = set()
        matched_equipment: set[str] = set()

        if self._nlp is not None and self._matcher is not None:
            doc = self._nlp(text)
            for match_id, start, end in self._matcher(doc):
                label = self._nlp.vocab.strings[match_id]
                span_text = doc[start:end].text
                if label == "SKILLS":
                    matched_skills.add(span_text)
                elif label == "EQUIPMENT":
                    matched_equipment.add(span_text)
        else:
            text_lower = text.lower()
            for skill in self.canonical_skills:
                if re.search(rf"\b{re.escape(skill.lower())}\b", text_lower):
                    matched_skills.add(skill)
            for eq in EQUIPMENT_KEYWORDS:
                if eq.lower() in text_lower:
                    matched_equipment.add(eq)

        semantic_matches: list[dict[str, Any]] = []
        if use_semantic and self.vector_index is not None:
            semantic_matches = self.vector_index.search(text, top_k=5, min_score=0.35)
            for m in semantic_matches:
                matched_skills.add(m["preferred_label"])

        return {
            "skills": sorted(matched_skills),
            "equipment": sorted(matched_equipment),
            "semantic_matches": semantic_matches,
        }
