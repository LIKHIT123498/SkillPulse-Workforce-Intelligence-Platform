"""Shared ETL utilities: caching in data/raw/, Kaggle/HTTP downloaders, and resilient fallbacks."""

import logging
import os
from pathlib import Path
from typing import Callable, Optional

import httpx

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DATA_RAW_DIR = ROOT_DIR / "data" / "raw"
DATA_PROCESSED_DIR = ROOT_DIR / "data" / "processed"

DATA_RAW_DIR.mkdir(parents=True, exist_ok=True)
DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

MAHARASHTRA_HUBS = {
    "mumbai": "Mumbai",
    "navi mumbai": "Thane",
    "thane": "Thane",
    "pune": "Pune",
    "pimpri": "Pune",
    "chinchwad": "Pune",
    "nagpur": "Nagpur",
    "nashik": "Nashik",
    "aurangabad": "Chhatrapati Sambhajinagar",
    "chhatrapati sambhajinagar": "Chhatrapati Sambhajinagar",
    "kolhapur": "Kolhapur",
    "solapur": "Solapur",
    "amravati": "Amravati",
    "jalgaon": "Jalgaon",
    "satara": "Satara",
    "sangli": "Sangli",
    "raigad": "Raigad",
    "palghar": "Palghar",
    "ahmednagar": "Ahilyanagar",
    "ahilyanagar": "Ahilyanagar",
}


def normalize_district(location: str) -> Optional[str]:
    """Map raw city/location string to canonical Maharashtra district name."""
    if not location:
        return None
    loc_lower = location.lower()
    for key, district in MAHARASHTRA_HUBS.items():
        if key in loc_lower:
            return district
    return None


def download_http_with_cache(
    url: str,
    cache_filename: str,
    fallback_generator: Optional[Callable[[Path], Path]] = None,
    timeout: float = 20.0,
) -> Path:
    """Check data/raw/ cache first, then attempt HTTP download, then fallback."""
    target = DATA_RAW_DIR / cache_filename
    if target.exists() and target.stat().st_size > 0:
        logger.info("Using cached file: %s", target)
        return target

    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
            target.write_bytes(resp.content)
            logger.info("Downloaded %s -> %s", url, target)
            return target
    except Exception as exc:
        logger.warning("HTTP download failed for %s (%s). Using fallback.", url, exc)
        if fallback_generator is not None:
            return fallback_generator(target)
        raise


def download_kaggle_with_cache(
    dataset_slug: str,
    expected_filename: str,
    fallback_generator: Callable[[Path], Path],
) -> Path:
    """Check data/raw/ cache, attempt Kaggle API download if configured, else fallback."""
    target = DATA_RAW_DIR / expected_filename
    if target.exists() and target.stat().st_size > 0:
        logger.info("Using cached Kaggle file: %s", target)
        return target

    has_kaggle_creds = (
        (Path.home() / ".kaggle" / "kaggle.json").exists()
        or (os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"))
    )

    if has_kaggle_creds:
        try:
            from kaggle.api.kaggle_api_extended import KaggleApi

            api = KaggleApi()
            api.authenticate()
            api.dataset_download_files(dataset_slug, path=str(DATA_RAW_DIR), unzip=True)
            if target.exists():
                logger.info("Downloaded Kaggle dataset %s -> %s", dataset_slug, target)
                return target
        except Exception as exc:
            logger.warning("Kaggle download failed for %s (%s). Using fallback.", dataset_slug, exc)
    else:
        logger.info("Kaggle credentials not found. Generating deterministic starter slice for %s.", expected_filename)

    return fallback_generator(target)
