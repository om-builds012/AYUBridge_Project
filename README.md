# AYUBridge — Bridging Traditional Indian Medicine with Digital Healthcare

> **Yukti Hackathon 2026** · **Team CodeVeda**  
> **Leader:** Vedika Shinde · **Members:** Om Tupere, Vedant Sasane, Poorva Gaikwad  
> **Institute:** AISSMS Institute of Information Technology (AISSMS IOIT)

AYUBridge is an API-based healthcare interoperability platform that connects **NAMASTE** (Ayurveda, Siddha, Unani) and **WHO ICD-11 TM2** terminology with existing **EMR/EHR** systems through standardized REST/JSON APIs without replacing hospital software or storing real patient PHI.

---

## Core Architecture & Modules

- **Landing Page & Vision Overview**: Explains terminology gaps, proposed API data flow, use cases, and Team CodeVeda attribution.
- **Authentication & Security (`JWT + bcrypt + RBAC`)**: Registration, login, logout, role-based access (`admin` / `user`), rate limiting, CORS, and audit trail logging.
- **Interactive Dashboard**: Live database metrics (total records, validated/partial/unmapped/unverified counts, coverage breakdown, recent searches, mapping activity).
- **Terminology Explorer**: Full-text search across terms, codes, native scripts, and descriptions with system/status/branch filters, sorting, pagination, and source provenance details.
- **Code Mapping Engine**: Transparent source-vs-target concept comparison (`validated`, `partial`, `unmapped`, `unverified`), evidence references, standardized JSON preview, and admin review workflow. **Never fabricates official equivalents.**
- **WHO ICD-11 Integration (`OAuth2 Client Credentials`)**: Configurable live WHO ICD-11 API v2 client with TM2 Chapter 26 filtering, rate-limit handling, caching, and clear Demonstration Mode fallback when credentials are absent.
- **NAMASTE Dataset Integration**: CSV/JSON dataset importer with schema validation, duplicate prevention, and source traceability (see `database/sample_namaste_import.csv`).
- **EMR/EHR Exchange Simulator & Developer Portal**: Zero-PHI exchange payload preview, copyable `curl` / `Python` / `TypeScript` snippets, and live Swagger (`/docs`) & ReDoc (`/redoc`).

---

## Project Structure

```text
AYUBridge/
  backend/
    alembic/              # Database migration environment & versions
    app/
      api/routes/         # FastAPI endpoints (auth, dashboard, terminology, mappings, integrations, admin)
      core/               # Config, security (JWT/bcrypt), SQLAlchemy database, demo seeder
      integrations/       # WHO ICD-11 OAuth2 client & NAMASTE CSV/JSON dataset service
      models/             # Normalized SQLAlchemy ORM tables
      schemas/            # Pydantic v2 request/response schemas
      services/           # Search, transparent mapping engine, audit & search history
      tests/              # Pytest suite (auth, RBAC, search, mapping, integrations)
    Dockerfile
    requirements.txt
  database/
    schema.sql            # PostgreSQL DDL reference
    sample_namaste_import.csv
  docs/
    ARCHITECTURE.md
  frontend/
    src/                  # React + TypeScript + Tailwind CSS SaaS UI
    Dockerfile
    nginx.conf
    package.json
  docker-compose.yml
  .env.example
```

---

## Quick Start (Local Development)

### 1. Configure Environment
```bash
cp .env.example .env
```
- For **PostgreSQL** locally, keep `DATABASE_URL=postgresql+psycopg://...` and ensure your database is running.
- For a **quick local hackathon demo without local PostgreSQL**, set:
  `DATABASE_URL=sqlite:///./ayubridge_demo.db`

### 2. Backend Setup (FastAPI + Alembic)
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
Open Swagger API docs at `http://localhost:8000/docs`.

### 3. Frontend Setup (React + Vite + Tailwind)
```bash
cd frontend
npm install
npm run dev
```
Open the web app at `http://localhost:5173`.

### 4. Local Demo Accounts (Development Only)
When `SEED_DEMO_DATA=true`, AYUBridge creates two clearly labelled local demo accounts (override passwords via `.env` before deploying):
- **Demo Practitioner (`user`)**: `practitioner@ayubridge.dev` / `ChangeMeUser123!`
- **Demo Admin (`admin`)**: `admin@ayubridge.dev` / `ChangeMeAdmin123!`

---

## Docker Compose Deployment (PostgreSQL + Backend + Frontend)

```bash
cp .env.example .env
# Edit .env and set a strong SECRET_KEY before running in production
docker compose up --build -d
```
- Frontend UI: `http://localhost:3000`
- Backend API & Swagger: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

---

## Running Automated Tests

### Backend (`pytest`)
```bash
cd backend
pytest -v
```

### Frontend (`vitest` + TypeScript build)
```bash
cd frontend
npm test
npm run build
```

---

## Configuring External Terminologies & Production Hosting

1. **WHO ICD-11 API (Free registration required)**:
   - Register at [https://icd.who.int/icdapi](https://icd.who.int/icdapi) for `WHO_ICD11_CLIENT_ID` and `WHO_ICD11_CLIENT_SECRET`.
   - Set them in `.env`. Without credentials, AYUBridge automatically operates in clearly labelled Demonstration Mode.
2. **NAMASTE Official Dataset**:
   - Point `NAMASTE_DATASET_PATH` to a legally obtained CSV/JSON file or upload via **Integrations -> NAMASTE Dataset Importer** (Admin role).
3. **Free-Tier Deployment Options**:
   - **Frontend**: Vercel or Netlify (`VITE_API_BASE_URL=https://your-backend-url`).
   - **Backend + PostgreSQL**: Render, Railway, or Supabase (PostgreSQL free tier) + Render/Fly.io container.

---

## Disclaimer & Standards Posture
- All bundled `DEMO-*` records are **illustrative placeholders** for demonstration and testing, not official clinical coding directives.
- AYUBridge stores **zero patient PHI/PII**.
- Evaluate official Indian EHR Standards and HL7 FHIR terminology profiles before claiming regulatory compliance.
