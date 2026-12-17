# AYUBridge — Technical Architecture (Phase 1 Analysis)

## 1. Source of Truth (Presentation Analysis)
Derived from the **AYUBridge — Bridging Traditional Indian Medicine with Digital Healthcare** presentation (Yukti Hackathon 2026 · Team CodeVeda · Leader: Vedika Shinde · Members: Om Tupere, Vedant Sasane, Poorva Gaikwad · Institute: AISSMS IOIT).

### Problem Statement
- Healthcare ecosystems run heterogeneous EMR/EHR and reporting tools with inconsistent vocabularies.
- Traditional Indian Medicine (Ayurveda, Siddha, Unani) terminologies such as **NAMASTE** and **WHO ICD-11 TM2** are disconnected from modern digital health workflows.
- Without a shared interoperability layer, every hospital or developer duplicates integration effort.

### Proposed Solution
AYUBridge acts as a non-invasive **API-based interoperability layer** between existing EMR/EHR systems and terminology sources:
1. **Terminology Search API**: Search medical terms, codes, and descriptions across NAMASTE and ICD-11 TM2.
2. **Code Mapping Engine**: Links source and target concepts transparently with explicit mapping status (`validated`, `partial`, `unmapped`, `unverified`) and source citations. Never fabricates official mappings.
3. **Integration API**: Returns standardized JSON payloads consumable by EMR/EHR systems and developer apps, plus a sandbox EMR/EHR Simulator view.
4. **Validation & Security**: JWT authentication, RBAC (`admin`, `user`), Pydantic validation, rate limiting, CORS controls, audit logging, and minimal patient-data storage (no real PHI stored).

## 2. System Data Flow
```
[Doctor / Existing EMR / Demo React UI]
        │  HTTPS / REST + JWT
        ▼
[AYUBridge FastAPI Gateway]
  ├── Auth & RBAC + Rate Limiting + Input Validation
  ├── Terminology Search Service
  ├── Code Mapping Engine (Status + Traceability)
  └── Audit & API Activity Logger
        │
        ├──► [PostgreSQL (SQLAlchemy + Alembic)] (Normalized store & cache)
        ├──► [WHO ICD-11 Integration Service] (Live OAuth2 API or Demo Mode)
        └──► [NAMASTE Integration Service] (CSV/JSON Dataset Importer or Demo Mode)
```

## 3. Standards & Compliance Posture
- AYUBridge evaluates Indian EHR Standards and HL7 FHIR terminology resource shapes conceptually, **without claiming official HL7 FHIR or ABDM/EHR certification compliance**.
- All bundled sample records are explicitly flagged with `is_demo_data = true` and `source_type = "illustrative_dataset"`.
- Live WHO ICD-11 API responses (when credentials are configured) are tagged `is_live_api = true` and kept strictly distinct from local demonstration data.
