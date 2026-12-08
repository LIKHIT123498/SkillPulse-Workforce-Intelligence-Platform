# SkillPulse Maharashtra (SIH Problem Statement 26134)

**Labour-Market Intelligence & Curriculum-Alignment Platform** for the **Government of Maharashtra – Department of Skills, Employment, Entrepreneurship and Innovation**.

---

## 1. Architecture Overview

- **Backend (`backend/`):** FastAPI, SQLAlchemy 2.0, PostgreSQL + `pgvector` (with automatic SQLite fallback for zero-config local testing).
- **ETL Pipelines (`backend/etl/`):** Automated ingestion with `data/raw/` caching and deterministic starter-slice fallbacks:
  1. **Naukri / LinkedIn India Jobs** (`jobs_etl.py`) — filtered for Maharashtra hubs (Mumbai, Pune, Nagpur, Nashik, Chhatrapati Sambhajinagar, Kolhapur, Thane).
  2. **ESCO Taxonomy** (`esco_etl.py`) — standardized `skills_en.csv` & `occupations_en.csv` knowledge graph.
  3. **NCVET NQR QPs/NOS & MSBTE/B.Tech Syllabi** (`curriculum_etl.py`) — PDF parsing via `pypdf` / `pdfplumber`.
  4. **MoSPI PLFS & OGD India** (`macro_etl.py`) — 36 Maharashtra districts macro labour, MSME, and ITI capacity.
- **NLP & ML Engine (`backend/ml_nlp/`):**
  - `ESCOVectorIndex`: `all-MiniLM-L6-v2` embeddings with dual-backend `pgvector` / NumPy cosine search.
  - `HybridSkillExtractor`: `spacy.matcher.PhraseMatcher` + ESCO semantic similarity + CSE & Maharashtra vocational skill/equipment dictionaries.
  - `compute_curriculum_alignment`: Weighted 0–100 score (skill coverage + TF-IDF + semantic similarity + employer overrides).
  - `classify_course_obsolescence`: `scikit-learn` `RandomForestClassifier` (*High Growth / Expand Seats*, *Needs Curriculum Revision*, *Oversupplied*, *Obsolete / Retire*).
  - `generate_course_outcomes`: Evidence-backed Bloom's Taxonomy COs & lab equipment upgrades.
- **Frontend (`frontend/`):** React + Vite + Tailwind CSS + Lucide icons.

---

## 2. Real Internet Dataset Setup

### A. Kaggle Jobs Dataset (Naukri / LinkedIn India)
```bash
pip install kaggle
# Place kaggle.json in ~/.kaggle/kaggle.json (or set KAGGLE_USERNAME & KAGGLE_KEY)
kaggle datasets download -d promptcloud/naukri-jobs-dataset -p data/raw --unzip
```

### B. ESCO Taxonomy CSV Bundle
Download the ESCO v1.1+ English CSV bundle (`skills_en.csv`, `occupations_en.csv`) from the European Commission ESCO portal and place them in `data/raw/`.

### C. NQR / MSBTE Syllabus PDFs
Upload any NCVET Qualification Pack (QP) or MSBTE/University syllabus PDF directly via the **Syllabus Analyzer & CO Diff** tab or `POST /api/syllabus/analyze`.

*(Note: If Kaggle credentials or full ESCO dumps are absent locally, `backend/etl/` automatically generates deterministic Maharashtra starter slices in `data/raw/`.)*

### D. Database Configuration (`DATABASE_URL`)
- **PostgreSQL + `pgvector` (Production):**
  ```bash
  export DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/skillpulse"
  ```
- **Zero-Config SQLite (Local Development):**
  Leave `DATABASE_URL` unset; SkillPulse automatically uses `backend/skillpulse_v2.db` with an in-memory NumPy cosine fallback.

---

## 3. One-Command Launch Steps

1. **Run ETL & Index ESCO Embeddings:**
   ```bash
   python -m backend.etl.run_all
   ```
2. **Start FastAPI Backend:**
   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   ```
3. **Start React Frontend:**
   ```bash
   cd frontend && npm install && npm run dev
   ```
4. **Run End-to-End Test Suite:**
   ```bash
   pytest backend/tests/test_sih26134_pipeline.py
   ```

---

## 4. Demo Walkthrough for SIH Evaluators

1. **Sync Real Datasets:** Click **Sync Real Datasets** in the top header to run `POST /api/etl/sync` and index ESCO embeddings.
2. **District Intelligence:** Search across all 36 Maharashtra districts (e.g., *Pune*, *Nagpur*, *Chhatrapati Sambhajinagar*) to inspect MSME/ITI capacity vs. active job demand and generated district modernization plans.
3. **Syllabus Analyzer & CO Diff:** Click **Load Sample MSBTE/NQR Syllabus** (or upload a PDF) and run **Run Live Gap Analysis** to view the 0–100 Alignment Score, missing skills, Bloom's Taxonomy COs, and lab equipment upgrades.
4. **Obsolescence Matrix:** Hover over courses in the interactive quadrant scatter plot to inspect *Alignment Score* vs. *Demand Velocity* and ML classifications.
5. **Employer Validation:** Submit an industry skill urgency override and click **Export District Action Plan (CSV)** to download the updated district plan.
