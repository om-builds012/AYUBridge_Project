from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_optional_user, require_admin
from app.core.config import get_settings
from app.core.database import get_db
from app.integrations.namaste import get_namaste_status, import_namaste_dataset
from app.integrations.who_icd11 import who_icd11_client
from app.models import MappingRelationship, TerminologyRecord, User
from app.schemas.integration import (
    EmrExchangeRequest,
    EmrExchangeResponse,
    IntegrationStatusResponse,
    NamasteImportResult,
    WhoSearchResponse,
)
from app.services.audit import record_audit_log
from app.services.terminology_service import serialize_terminology_record

router = APIRouter(prefix="/integrations", tags=["External Integrations & EMR Exchange"])


@router.get("/status", response_model=IntegrationStatusResponse)
def get_integrations_status(db: Session = Depends(get_db)):
    return IntegrationStatusResponse(
        who_icd11=who_icd11_client.get_status(),
        namaste=get_namaste_status(db),
        standards_notice=(
            "AYUBridge is an interoperability prototype. Evaluate official Indian EHR Standards "
            "and relevant HL7 FHIR profiles before claiming regulatory compliance."
        ),
    )


@router.get("/who-icd11/search", response_model=WhoSearchResponse)
async def search_who_icd11(
    q: str = Query(..., min_length=1, max_length=200),
    chapter: str = Query(default="26", max_length=16, description="ICD-11 chapter filter (26 = TM2)"),
    request: Request = None,  # type: ignore[assignment]
    db: Session = Depends(get_db),
    optional_user: Optional[User] = Depends(get_optional_user),
):
    response = await who_icd11_client.search(db, q, chapter_filter=chapter)
    client_ip = request.client.host if request and request.client else "unknown"
    record_audit_log(
        db,
        action="WHO_ICD11_SEARCH",
        resource_type="who_icd11_api",
        resource_id=q.strip()[:100],
        status="success" if response.is_live_api else "demo_fallback",
        user_id=optional_user.id if optional_user else None,
        ip_address=client_ip,
        details={"mode": response.mode, "result_count": len(response.results)},
    )
    return response


@router.post("/namaste/import", response_model=NamasteImportResult)
async def import_namaste_file(
    request: Request,
    file: Optional[UploadFile] = File(default=None),
    source_reference: str = Form(default="Official/Configured NAMASTE Dataset Import"),
    mark_as_demo: bool = Form(default=True),
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    if file is not None:
        raw_bytes = await file.read()
        if len(raw_bytes) > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Dataset file exceeds 5 MB upload limit.",
            )
        try:
            content = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded dataset must be UTF-8 encoded CSV or JSON.",
            ) from exc
        file_ext = Path(file.filename or "dataset.csv").suffix.lstrip(".") or "csv"
    elif settings.NAMASTE_DATASET_PATH:
        configured_path = Path(settings.NAMASTE_DATASET_PATH)
        if not configured_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Configured NAMASTE_DATASET_PATH does not exist: {configured_path}",
            )
        content = configured_path.read_text(encoding="utf-8-sig")
        file_ext = configured_path.suffix.lstrip(".") or "csv"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide a CSV/JSON file upload or configure NAMASTE_DATASET_PATH.",
        )

    try:
        result = import_namaste_dataset(
            db,
            content=content,
            file_ext=file_ext,
            default_source_ref=source_reference.strip(),
            mark_as_demo=mark_as_demo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    client_ip = request.client.host if request.client else "unknown"
    record_audit_log(
        db,
        action="NAMASTE_DATASET_IMPORT",
        resource_type="terminology_system",
        resource_id="NAMASTE",
        status="success",
        user_id=admin_user.id,
        ip_address=client_ip,
        details=result.model_dump(),
    )
    return result


@router.post("/emr/exchange", response_model=EmrExchangeResponse)
def simulate_emr_exchange(
    payload: EmrExchangeRequest,
    request: Request,
    db: Session = Depends(get_db),
    optional_user: Optional[User] = Depends(get_optional_user),
):
    """
    Generate a standardized interoperability JSON response for an EMR/EHR system.
    Stores zero patient PHI — only synthetic non-identifying encounter references.
    """
    record = (
        db.query(TerminologyRecord)
        .options(
            joinedload(TerminologyRecord.system),
            joinedload(TerminologyRecord.outgoing_mappings).joinedload(MappingRelationship.target_record),
            joinedload(TerminologyRecord.incoming_mappings).joinedload(MappingRelationship.source_record),
        )
        .filter(TerminologyRecord.terminology_code.ilike(payload.terminology_code.strip()))
        .first()
    )
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Terminology code '{payload.terminology_code}' was not found.",
        )

    serialized = serialize_terminology_record(record)
    exchange_payload = {
        "schema_version": "ayubridge.exchange.v1",
        "emr_consumer": payload.emr_system_name.strip(),
        "encounter_reference": payload.encounter_reference.strip(),
        "terminology_name": serialized.terminology_name,
        "medical_term": serialized.medical_term,
        "terminology_code": serialized.terminology_code,
        "mapped_code": serialized.mapped_code if payload.include_target_mapping else None,
        "mapped_term": serialized.mapped_term if payload.include_target_mapping else None,
        "mapping_status": serialized.mapping_status,
        "source": serialized.source,
        "is_demo_data": serialized.is_demo_data,
        "patient_data_stored": False,
    }

    client_ip = request.client.host if request.client else "unknown"
    record_audit_log(
        db,
        action="EMR_EXCHANGE_PREVIEW",
        resource_type="emr_exchange",
        resource_id=serialized.terminology_code,
        status="success",
        user_id=optional_user.id if optional_user else None,
        ip_address=client_ip,
        details={"emr_system": payload.emr_system_name, "mapping_status": serialized.mapping_status},
    )

    return EmrExchangeResponse(
        emr_system_name=payload.emr_system_name.strip(),
        encounter_reference=payload.encounter_reference.strip(),
        phi_stored=False,
        exchange_timestamp=datetime.now(timezone.utc),
        interoperability_payload=exchange_payload,
        standards_disclaimer=(
            "Standardized AYUBridge JSON exchange preview. Does not claim formal HL7 FHIR or Indian EHR certification."
        ),
    )
