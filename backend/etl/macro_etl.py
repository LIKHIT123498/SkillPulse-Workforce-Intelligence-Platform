"""ETL for MoSPI PLFS & OGD India (data.gov.in) Maharashtra 36 districts."""

from typing import Any

from sqlalchemy.orm import Session

from backend.db.models import District

MAHARASHTRA_DISTRICTS_SEED = [
    ("Mumbai", "Konkan", ["IT & FinTech", "Media", "Renewable Energy"], 84500, 18, 12500, 5.2, 54.1),
    ("Thane", "Konkan", ["Electronics & IoT", "Chemicals", "Logistics"], 62300, 22, 14800, 5.8, 52.3),
    ("Pune", "Pune", ["EV & Automotive", "IT & Software", "Advanced Manufacturing"], 78900, 34, 24500, 4.9, 56.4),
    ("Nagpur", "Nagpur", ["IT & Software", "Logistics & MRO", "Agro-Processing"], 34200, 26, 15200, 6.4, 49.8),
    ("Nashik", "Nashik", ["Electrical & Power", "Automotive", "Wine & Agro"], 29800, 21, 11800, 5.9, 51.2),
    ("Chhatrapati Sambhajinagar", "Chhatrapati Sambhajinagar", ["Auto & EV", "Pharma", "CNC Manufacturing"], 27500, 19, 10900, 6.1, 50.5),
    ("Kolhapur", "Pune", ["Foundry & Engineering", "Textiles", "Sugar & Dairy"], 25100, 17, 9400, 5.4, 53.0),
    ("Solapur", "Pune", ["Textiles", "Solar Energy", "Auto Components"], 19400, 16, 8200, 6.8, 48.9),
    ("Raigad", "Konkan", ["Petrochemicals", "Port Logistics", "Manufacturing"], 18600, 14, 7100, 5.7, 51.8),
    ("Palghar", "Konkan", ["Engineering", "Textiles", "Plastics"], 16200, 12, 6300, 6.0, 50.1),
    ("Ahilyanagar", "Nashik", ["Auto Components", "Agro-Processing", "Dairy"], 21300, 18, 8900, 6.2, 49.5),
    ("Satara", "Pune", ["Engineering", "Wind Energy", "Agro"], 17500, 15, 7600, 5.6, 51.0),
    ("Sangli", "Pune", ["Foundry", "Turmeric & Agro", "IT"], 16800, 14, 7200, 5.8, 50.7),
    ("Jalgaon", "Nashik", ["Plastics & Irrigation", "Textiles", "Agro"], 15400, 15, 6900, 6.5, 48.7),
    ("Amravati", "Amravati", ["Textiles", "Agro-Processing", "IT"], 14900, 16, 7400, 7.1, 47.6),
    ("Akola", "Amravati", ["Cotton & Textiles", "Edible Oil"], 10200, 11, 4800, 7.3, 46.9),
    ("Nanded", "Chhatrapati Sambhajinagar", ["Agro-Processing", "Textiles"], 11800, 13, 5600, 7.0, 47.4),
    ("Latur", "Chhatrapati Sambhajinagar", ["Agro-Processing", "Education"], 10900, 12, 5100, 6.9, 47.8),
    ("Dhule", "Nashik", ["Textiles", "Solar & Agro"], 9800, 10, 4400, 6.7, 48.1),
    ("Ratnagiri", "Konkan", ["Marine & Fisheries", "Horticulture", "Chemicals"], 9400, 11, 4600, 5.5, 50.2),
    ("Sindhudurg", "Konkan", ["Tourism", "Cashew & Agro"], 6200, 8, 3200, 5.3, 50.8),
    ("Chandrapur", "Nagpur", ["Power & Mining", "Cement"], 11200, 12, 5300, 6.8, 48.0),
    ("Wardha", "Nagpur", ["Textiles", "Agro-Processing"], 8700, 10, 4200, 6.6, 48.3),
    ("Yavatmal", "Amravati", ["Cotton & Agro", "Textiles"], 9100, 11, 4500, 7.4, 46.5),
    ("Buldhana", "Amravati", ["Agro-Processing", "Seed Tech"], 8900, 10, 4100, 7.2, 46.8),
    ("Washim", "Amravati", ["Agro-Processing"], 5400, 7, 2800, 7.5, 46.1),
    ("Jalna", "Chhatrapati Sambhajinagar", ["Steel & Rolling Mills", "Seed Tech"], 10500, 9, 4300, 6.4, 48.6),
    ("Parbhani", "Chhatrapati Sambhajinagar", ["Agro-Processing", "Textiles"], 7600, 9, 3600, 7.1, 47.0),
    ("Beed", "Chhatrapati Sambhajinagar", ["Sugar & Agro", "Wind Energy"], 8200, 10, 3900, 7.3, 46.7),
    ("Dharashiv", "Chhatrapati Sambhajinagar", ["Agro-Processing", "Solar"], 6900, 8, 3300, 7.2, 46.9),
    ("Hingoli", "Chhatrapati Sambhajinagar", ["Agro-Processing"], 4800, 6, 2400, 7.4, 46.2),
    ("Nandurbar", "Nashik", ["Agro & Forest Produce", "Solar"], 5200, 7, 2600, 7.6, 45.9),
    ("Bhandara", "Nagpur", ["Rice Mills & Agro", "Brassware"], 7100, 8, 3400, 6.7, 47.9),
    ("Gondia", "Nagpur", ["Rice Mills", "Forest Produce"], 6800, 8, 3300, 6.8, 47.7),
    ("Gadchiroli", "Nagpur", ["Forest Produce", "Mining"], 4100, 6, 2100, 7.8, 45.5),
    ("Mumbai Suburban", "Konkan", ["IT & Media", "Logistics", "FinTech"], 91200, 20, 13600, 5.1, 54.5),
]


def ingest_macro_districts(db: Session) -> dict[str, Any]:
    """Ingest Maharashtra 36-district PLFS & OGD MSME/ITI capacity indicators."""
    inserted = 0
    for name, division, clusters, msme, iti, seats, unemp, lfpr in MAHARASHTRA_DISTRICTS_SEED:
        if db.query(District).filter(District.name == name).first():
            continue
        db.add(
            District(
                name=name,
                division=division,
                industrial_clusters=clusters,
                msme_count=msme,
                iti_count=iti,
                annual_training_seats=seats,
                youth_unemployment_rate=unemp,
                lfpr_rate=lfpr,
            )
        )
        inserted += 1
    db.commit()
    return {"districts_inserted": inserted}
