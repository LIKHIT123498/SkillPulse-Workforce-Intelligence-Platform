"""Course Obsolescence & Oversupply Classifier (scikit-learn) with explainable features."""

from datetime import datetime
from typing import Any

import numpy as np
from sklearn.ensemble import RandomForestClassifier


# Synthetic calibration samples: [demand_velocity, syllabus_age_years, supply_demand_ratio, alignment_score]
_CALIBRATION_X = np.array(
    [
        [0.85, 1.0, 0.4, 82.0],   # High Growth / Expand Seats
        [0.75, 2.0, 0.5, 78.0],   # High Growth / Expand Seats
        [0.65, 5.0, 0.9, 48.0],   # Needs Curriculum Revision
        [0.55, 6.0, 1.1, 42.0],   # Needs Curriculum Revision
        [0.15, 4.0, 2.5, 55.0],   # Oversupplied
        [0.10, 5.0, 3.0, 50.0],   # Oversupplied
        [0.05, 9.0, 2.8, 22.0],   # Obsolete / Retire
        [0.02, 10.0, 3.5, 18.0],  # Obsolete / Retire
    ],
    dtype=np.float32,
)
_CALIBRATION_Y = np.array(
    [
        "High Growth / Expand Seats",
        "High Growth / Expand Seats",
        "Needs Curriculum Revision",
        "Needs Curriculum Revision",
        "Oversupplied",
        "Oversupplied",
        "Obsolete / Retire",
        "Obsolete / Retire",
    ]
)

_MODEL = RandomForestClassifier(n_estimators=25, random_state=42)
_MODEL.fit(_CALIBRATION_X, _CALIBRATION_Y)


def classify_course_obsolescence(
    alignment_score: float,
    last_revised_year: int,
    annual_intake: int,
    local_job_openings: int,
    demand_velocity: float = 0.5,
) -> dict[str, Any]:
    """Classify course status and return transparent feature breakdown."""
    current_year = datetime.now().year
    syllabus_age = max(0, current_year - last_revised_year)
    effective_openings = max(local_job_openings, 1)
    supply_demand_ratio = round(annual_intake / (effective_openings * 10.0), 2)

    features = np.array([[demand_velocity, syllabus_age, supply_demand_ratio, alignment_score]], dtype=np.float32)
    status = str(_MODEL.predict(features)[0])
    probs = _MODEL.predict_proba(features)[0]
    confidence = round(float(np.max(probs)), 3)

    return {
        "obsolescence_status": status,
        "confidence": confidence,
        "features": {
            "demand_velocity": round(demand_velocity, 2),
            "syllabus_age_years": syllabus_age,
            "supply_demand_ratio": supply_demand_ratio,
            "alignment_score": alignment_score,
        },
    }
