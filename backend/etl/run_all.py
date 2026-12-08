"""Orchestrator for all Phase 1 ETL pipelines."""

from typing import Any

from backend.db.database import SessionLocal, init_db
from .curriculum_etl import ingest_curricula
from .esco_etl import ingest_esco
from .jobs_etl import ingest_jobs
from .macro_etl import ingest_macro_districts


def run_full_etl() -> dict[str, Any]:
    """Initialize DB and run all ETL pipelines in dependency order."""
    init_db()
    db = SessionLocal()
    try:
        macro_res = ingest_macro_districts(db)
        esco_res = ingest_esco(db)
        jobs_res = ingest_jobs(db)
        curr_res = ingest_curricula(db)
        return {
            "status": "success",
            **macro_res,
            **esco_res,
            **jobs_res,
            **curr_res,
        }
    finally:
        db.close()


if __name__ == "__main__":
    print(run_full_etl())
