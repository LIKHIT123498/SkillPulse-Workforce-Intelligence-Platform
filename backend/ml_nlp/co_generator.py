"""Evidence-backed Bloom's Taxonomy Course Outcome (CO) & Modernization Generator."""

from typing import Any


BLOOM_VERBS = {
    "Apply": "Apply",
    "Analyze": "Analyze",
    "Design": "Design and validate",
    "Evaluate": "Evaluate and optimize",
}

EQUIPMENT_BY_SECTOR = {
    "EV & Automotive": ["EV Battery Test Bench", "CAN Bus Analyzer", "Insulated HV Safety Kit"],
    "Advanced Manufacturing": ["5-Axis CNC Simulator", "Fanuc Robotic Arm", "Siemens S7-1200 PLC Kit"],
    "IT & Software": ["Cloud GPU Lab Credits", "Docker/Kubernetes Sandbox Cluster"],
    "Renewable Energy": ["Solar PV Training Rig", "PVsyst Academic Licenses", "Smart Grid Inverter Bench"],
    "Electronics & IoT": ["Embedded IoT Sensor Nodes", "Oscilloscope & Logic Analyzer"],
}


def generate_course_outcomes(
    course_title: str,
    sector: str,
    district_name: str,
    missing_skills: list[dict[str, Any]],
    current_equipment: list[str],
) -> dict[str, Any]:
    """Generate Bloom's Taxonomy COs, deprecated topics, equipment upgrades, and trainer modules."""
    generated_cos: list[dict[str, Any]] = []
    bloom_levels = ["Apply", "Analyze", "Design", "Evaluate"]

    for idx, item in enumerate(missing_skills[:4]):
        skill = item["skill"]
        share = item.get("demand_share_pct", 0.0)
        level = bloom_levels[idx % len(bloom_levels)]
        verb = BLOOM_VERBS[level]
        generated_cos.append(
            {
                "co_code": f"CO{idx + 1}",
                "bloom_level": level,
                "statement": f"{verb} {skill} workflows to solve industry-grade {sector} problems in {district_name}.",
                "evidence_citation": f"Required in {share}% of active {district_name}/{sector} job postings.",
            }
        )

    recommended_eq = EQUIPMENT_BY_SECTOR.get(sector, ["Industry-Standard Simulation Lab"])
    current_lower = {e.lower() for e in current_equipment}
    equipment_gaps = [eq for eq in recommended_eq if eq.lower() not in current_lower]

    trainer_modules = [
        f"40-hr Faculty Development Program (FDP) on {m['skill']}" for m in missing_skills[:3]
    ]

    return {
        "generated_cos": generated_cos,
        "equipment_gaps": equipment_gaps,
        "trainer_upskilling_modules": trainer_modules,
    }
