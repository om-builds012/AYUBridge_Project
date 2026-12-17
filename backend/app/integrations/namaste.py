import csv
import io
import json
from pathlib import Path
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import TerminologyRecord, TerminologySystem
from app.schemas.integration import NamasteImportResult, NamasteIntegrationStatusOut


REQUIRED_FIELDS = {"terminology_code", "medical_term", "system_branch", "source_reference"}


def get_namaste_status(db: Session) -> NamasteIntegrationStatusOut:
    settings = get_settings()
    namaste_sys = db.query(TerminologySystem).filter(TerminologySystem.code == "NAMASTE").first()
    count = (
        db.query(TerminologyRecord).filter(TerminologyRecord.system_id == namaste_sys.id).count()
        if namaste_sys
        else 0
    )
    configured = bool(settings.NAMASTE_DATASET_PATH and Path(settings.NAMASTE_DATASET_PATH).exists())
    return NamasteIntegrationStatusOut(
        dataset_path_configured=configured,
        dataset_path=settings.NAMASTE_DATASET_PATH or None,
        allow_demo_dataset=settings.NAMASTE_ALLOW_DEMO_DATASET,
        total_namaste_records=count,
        mode="configured_dataset" if configured else "illustrative_demo_dataset",
    )


def _parse_rows_from_content(content: str, file_ext: str) -> List[Dict[str, Any]]:
    ext = file_ext.lower().lstrip(".")
    if ext == "json":
        parsed = json.loads(content)
        if not isinstance(parsed, list):
            raise ValueError("JSON dataset must be an array of terminology objects.")
        return parsed
    if ext == "csv":
        reader = csv.DictReader(io.StringIO(content))
        return [dict(row) for row in reader]
    raise ValueError("Unsupported format. Only CSV and JSON files are accepted.")


def import_namaste_dataset(
    db: Session,
    *,
    content: str,
    file_ext: str,
    default_source_ref: str = "Uploaded NAMASTE Dataset",
    mark_as_demo: bool = True,
) -> NamasteImportResult:
    """
    Validate and import structured NAMASTE terminology records into PostgreSQL/SQLAlchemy.
    Prevents duplicates per (system_id, terminology_code) and supports idempotent updates.
    """
    namaste_sys = db.query(TerminologySystem).filter(TerminologySystem.code == "NAMASTE").first()
    if not namaste_sys:
        namaste_sys = TerminologySystem(
            code="NAMASTE",
            name="NAMASTE (National AYUSH Morbidity and Standardized Terminologies Electronic)",
            version="Imported-Dataset",
            authority="Ministry of AYUSH, Government of India",
            description="Configurable NAMASTE terminology dataset store.",
            source_url="https://namstp.ayush.gov.in/",
            is_demo_data=mark_as_demo,
        )
        db.add(namaste_sys)
        db.flush()

    rows = _parse_rows_from_content(content, file_ext)

    imported_count = 0
    updated_count = 0
    skipped_duplicates = 0
    invalid_rows: List[str] = []
    seen_codes_in_batch: set[str] = set()

    for idx, row in enumerate(rows, start=1):
        normalized = {str(k).strip(): (str(v).strip() if v is not None else "") for k, v in row.items()}
        missing = [field for field in REQUIRED_FIELDS if not normalized.get(field)]
        if missing:
            invalid_rows.append(f"Row {idx}: missing required field(s) {', '.join(sorted(missing))}")
            continue

        code = normalized["terminology_code"][:100]
        if code in seen_codes_in_batch:
            skipped_duplicates += 1
            continue
        seen_codes_in_batch.add(code)

        raw_synonyms = normalized.get("synonyms", "")
        if raw_synonyms.startswith("["):
            try:
                synonyms_list = json.loads(raw_synonyms)
            except ValueError:
                synonyms_list = [s.strip() for s in raw_synonyms.split("|") if s.strip()]
        else:
            synonyms_list = [s.strip() for s in raw_synonyms.split("|") if s.strip()]

        is_demo_flag = mark_as_demo
        if "is_demo_data" in normalized and normalized["is_demo_data"].lower() in {"false", "0", "no"}:
            is_demo_flag = False

        existing = (
            db.query(TerminologyRecord)
            .filter(
                TerminologyRecord.system_id == namaste_sys.id,
                TerminologyRecord.terminology_code == code,
            )
            .first()
        )

        if existing:
            changed = (
                existing.medical_term != normalized["medical_term"][:255]
                or existing.description != normalized.get("description", "")
                or existing.source_reference != (normalized.get("source_reference") or default_source_ref)[:300]
            )
            if changed:
                existing.medical_term = normalized["medical_term"][:255]
                existing.native_term = normalized.get("native_term", existing.native_term)[:255]
                existing.system_branch = normalized["system_branch"][:120]
                existing.description = normalized.get("description", existing.description)
                existing.synonyms_json = json.dumps(synonyms_list)
                existing.source_reference = (normalized.get("source_reference") or default_source_ref)[:300]
                existing.source_url = normalized.get("source_url", existing.source_url)[:500]
                existing.is_demo_data = is_demo_flag
                updated_count += 1
            else:
                skipped_duplicates += 1
        else:
            db.add(
                TerminologyRecord(
                    system_id=namaste_sys.id,
                    terminology_code=code,
                    medical_term=normalized["medical_term"][:255],
                    native_term=normalized.get("native_term", "")[:255],
                    system_branch=normalized["system_branch"][:120],
                    description=normalized.get("description", ""),
                    synonyms_json=json.dumps(synonyms_list),
                    source_reference=(normalized.get("source_reference") or default_source_ref)[:300],
                    source_url=normalized.get("source_url", "")[:500],
                    is_demo_data=is_demo_flag,
                    is_live_cached=False,
                )
            )
            imported_count += 1

    db.commit()
    return NamasteImportResult(
        imported_count=imported_count,
        updated_count=updated_count,
        skipped_duplicates=skipped_duplicates,
        invalid_rows=invalid_rows[:25],
        source_reference=default_source_ref,
        is_demo_data=mark_as_demo,
    )
