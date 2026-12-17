import json
import math
from typing import List, Optional, Tuple

from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session, joinedload

from app.models import MappingRelationship, TerminologyRecord, TerminologySystem
from app.schemas.terminology import (
    MappingSummaryOut,
    PaginatedTerminologyResponse,
    TerminologyDetailOut,
    TerminologyItemOut,
)


STATUS_PRIORITY = {"validated": 1, "partial": 2, "unverified": 3, "unmapped": 4}


def _parse_synonyms(raw_json: str) -> List[str]:
    try:
        parsed = json.loads(raw_json)
        return [str(s) for s in parsed] if isinstance(parsed, list) else []
    except (ValueError, TypeError):
        return []


def _best_mapping_for_record(record: TerminologyRecord) -> Tuple[Optional[str], Optional[str], str]:
    """Resolve the highest-priority outgoing or incoming mapping summary for display."""
    candidates: List[Tuple[int, Optional[str], Optional[str], str]] = []

    for m in record.outgoing_mappings:
        prio = STATUS_PRIORITY.get(m.mapping_status, 99)
        tgt_code = m.target_record.terminology_code if m.target_record else None
        tgt_term = m.target_record.medical_term if m.target_record else None
        candidates.append((prio, tgt_code, tgt_term, m.mapping_status))

    for m in record.incoming_mappings:
        prio = STATUS_PRIORITY.get(m.mapping_status, 99)
        src_code = m.source_record.terminology_code if m.source_record else None
        src_term = m.source_record.medical_term if m.source_record else None
        candidates.append((prio, src_code, src_term, m.mapping_status))

    if not candidates:
        return None, None, "unmapped"

    candidates.sort(key=lambda item: item[0])
    _, code, term, status = candidates[0]
    return code, term, status


def serialize_terminology_record(record: TerminologyRecord) -> TerminologyItemOut:
    mapped_code, mapped_term, mapping_status = _best_mapping_for_record(record)
    disclaimer = (
        "Live WHO ICD-11 API cached record."
        if record.is_live_cached and not record.is_demo_data
        else "Illustrative demonstration record, not an official medical code or clinical directive."
    )
    return TerminologyItemOut(
        id=record.id,
        terminology_name=record.system.name if record.system else "Unknown System",
        system_code=record.system.code if record.system else "UNKNOWN",
        medical_term=record.medical_term,
        native_term=record.native_term,
        system_branch=record.system_branch,
        terminology_code=record.terminology_code,
        mapped_code=mapped_code,
        mapped_term=mapped_term,
        mapping_status=mapping_status,
        source=record.source_reference,
        source_url=record.source_url,
        description=record.description,
        synonyms=_parse_synonyms(record.synonyms_json),
        is_demo_data=record.is_demo_data,
        is_live_api=record.is_live_cached and not record.is_demo_data,
        disclaimer=disclaimer,
    )


def search_terminology_records(
    db: Session,
    *,
    q: str = "",
    system: str = "ALL",
    mapping_status: str = "ALL",
    branch: str = "ALL",
    sort_by: str = "medical_term",
    sort_dir: str = "asc",
    page: int = 1,
    page_size: int = 10,
) -> PaginatedTerminologyResponse:
    query = db.query(TerminologyRecord).options(
        joinedload(TerminologyRecord.system),
        joinedload(TerminologyRecord.outgoing_mappings).joinedload(MappingRelationship.target_record),
        joinedload(TerminologyRecord.incoming_mappings).joinedload(MappingRelationship.source_record),
    )

    if system and system.upper() != "ALL":
        query = query.join(TerminologySystem).filter(TerminologySystem.code == system.upper())

    if branch and branch.upper() != "ALL":
        query = query.filter(TerminologyRecord.system_branch.ilike(f"%{branch.strip()}%"))

    clean_q = q.strip()
    if clean_q:
        like_pattern = f"%{clean_q}%"
        query = query.filter(
            or_(
                TerminologyRecord.medical_term.ilike(like_pattern),
                TerminologyRecord.terminology_code.ilike(like_pattern),
                TerminologyRecord.native_term.ilike(like_pattern),
                TerminologyRecord.description.ilike(like_pattern),
                TerminologyRecord.synonyms_json.ilike(like_pattern),
            )
        )

    sort_column_map = {
        "medical_term": TerminologyRecord.medical_term,
        "terminology_code": TerminologyRecord.terminology_code,
        "system_branch": TerminologyRecord.system_branch,
        "created_at": TerminologyRecord.created_at,
    }
    sort_col = sort_column_map.get(sort_by, TerminologyRecord.medical_term)
    query = query.order_by(desc(sort_col) if sort_dir.lower() == "desc" else asc(sort_col))

    all_records = query.all()
    serialized = [serialize_terminology_record(rec) for rec in all_records]

    if mapping_status and mapping_status.upper() != "ALL":
        target_status = mapping_status.lower()
        serialized = [item for item in serialized if item.mapping_status == target_status]

    total = len(serialized)
    total_pages = max(1, math.ceil(total / page_size))
    offset = (page - 1) * page_size
    paginated_items = serialized[offset : offset + page_size]

    has_live = any(item.is_live_api for item in serialized)
    data_mode = "mixed" if has_live else "demo"

    return PaginatedTerminologyResponse(
        items=paginated_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        data_mode=data_mode,
    )


def get_terminology_detail(db: Session, record_id: int) -> Optional[TerminologyDetailOut]:
    record = (
        db.query(TerminologyRecord)
        .options(
            joinedload(TerminologyRecord.system),
            joinedload(TerminologyRecord.outgoing_mappings)
            .joinedload(MappingRelationship.target_record)
            .joinedload(TerminologyRecord.system),
            joinedload(TerminologyRecord.outgoing_mappings).joinedload(MappingRelationship.mapping_source),
            joinedload(TerminologyRecord.incoming_mappings)
            .joinedload(MappingRelationship.source_record)
            .joinedload(TerminologyRecord.system),
            joinedload(TerminologyRecord.incoming_mappings).joinedload(MappingRelationship.mapping_source),
        )
        .filter(TerminologyRecord.id == record_id)
        .first()
    )
    if not record:
        return None

    base = serialize_terminology_record(record)
    mappings_out: List[MappingSummaryOut] = []

    for m in record.outgoing_mappings:
        mappings_out.append(
            MappingSummaryOut(
                id=m.id,
                mapping_status=m.mapping_status,
                relationship_type=m.relationship_type,
                target_system=m.target_record.system.code if m.target_record and m.target_record.system else None,
                target_code=m.target_record.terminology_code if m.target_record else None,
                target_term=m.target_record.medical_term if m.target_record else None,
                explanation=m.explanation,
                evidence_reference=m.evidence_reference,
                source_name=m.mapping_source.name if m.mapping_source else "Unknown",
                is_demo_data=m.is_demo_data,
            )
        )

    for m in record.incoming_mappings:
        mappings_out.append(
            MappingSummaryOut(
                id=m.id,
                mapping_status=m.mapping_status,
                relationship_type=m.relationship_type,
                target_system=m.source_record.system.code if m.source_record and m.source_record.system else None,
                target_code=m.source_record.terminology_code if m.source_record else None,
                target_term=m.source_record.medical_term if m.source_record else None,
                explanation=m.explanation,
                evidence_reference=m.evidence_reference,
                source_name=m.mapping_source.name if m.mapping_source else "Unknown",
                is_demo_data=m.is_demo_data,
            )
        )

    return TerminologyDetailOut(
        **base.model_dump(),
        created_at=record.created_at,
        updated_at=record.updated_at,
        mappings=mappings_out,
    )
