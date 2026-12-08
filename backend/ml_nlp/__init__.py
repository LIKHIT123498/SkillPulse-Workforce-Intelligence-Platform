"""NLP & ML Intelligence Engine for SkillPulse."""

from .alignment_engine import compute_curriculum_alignment
from .co_generator import generate_course_outcomes
from .esco_index import ESCOVectorIndex, get_embedding
from .obsolescence_model import classify_course_obsolescence
from .skill_extractor import HybridSkillExtractor

__all__ = [
    "ESCOVectorIndex",
    "get_embedding",
    "HybridSkillExtractor",
    "compute_curriculum_alignment",
    "classify_course_obsolescence",
    "generate_course_outcomes",
]
