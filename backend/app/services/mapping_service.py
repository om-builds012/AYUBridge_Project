import math
from typing import Optional

from sqlalchemy import desc, or_
from sqlalchemy.orm import Session, joinedload

from app.models import MappingRelationship, MappingSource, TerminologyRecord, TerminologySystem
from app.schemas.mapping import (
    MappingCompareRequest,
    MappingCompareResponse,
    MappingConceptSummary,
    MappingCreateRequest,
    MappingItemOut,
    PaginatedMappingResponse,
)


def _to_concept_summary(rec: TerminologyRecord) -> MappingConceptSummary:
    return MappingConceptSummary(
        id=rec.id,
        system_code=rec.system.code if rec.system else "UNKNOWN",
        terminology_name=rec.system.name if rec.system else "Unknown",
        terminology_code=rec.terminology_code,
        medical_term=rec.medical_term,
        native_term=rec.native_term,
        system_branch=rec.system_branch,
        description=rec.description,
        source_reference=rec.source_reference,
        is_demo_data=rec.is_demo_data,
    )


def serialize_mapping(m: MappingRelationship) -> MappingItemOut:
    src = m.source_record
    tgt = m.target_record
    return MappingItemOut(
        id=m.id,
        terminology_name=src.system.name if src and src.system else "Unknown",
        medical_term=src.medical_term if src else "Unknown",
        terminology_code=src.terminology_code if src else "UNKNOWN",
        mapped_code=tgt.terminology_code if tgt else None,
        mapped_term=tgt.medical_term if tgt else None,
        target_system_code=tgt.system.code if tgt and tgt.system else None,
        mapping_status=m.mapping_status,
        relationship_type=m.relationship_type,
        explanation=m.explanation,
        evidence_reference=m.evidence_reference,
        source=m.mapping_source.name if m.mapping_source else "Unknown",
        source_type=m.mapping_source.source_type if m.mapping_source else "illustrative_dataset",
        is_official=m.mapping_source.is_official if m.mapping_source else False,
        is_demo_data=m.is_demo_data,
        source_concept=_to_concept_summary(src),
        target_concept=_to_concept_summary(tgt) if tgt else None,
        created_at=m.created_at,
        updated_at=m.updated_at,
    )


def search_mappings(
    db: Session,
    *,
    q: str = "",
    status: str = "ALL",
    source_system: str = "ALL",
    page: int = 1,
    page_size: int = 10,
) -> PaginatedMappingResponse:
    query = db.query(MappingRelationship).options(
        joinedload(MappingRelationship.source_record).joinedload(TerminologyRecord.system),
        joinedload(MappingRelationship.target_record).joinedload(TerminologyRecord.system),
        joinedload(MappingRelationship.mapping_source),
    )

    if status and status.upper() != "ALL":
        query = query.filter(MappingRelationship.mapping_status == status.lower())

    all_rows = query.order_by(desc(MappingRelationship.updated_at)).all()

    filtered = []
    clean_q = q.strip().lower()
    sys_filter = source_system.strip().upper()

    for m in all_rows:
        src = m.source_record
        tgt = m.target_record
        if sys_filter and sys_filter != "ALL":
            src_code = src.system.code.upper() if src and src.system else ""
            tgt_code = tgt.system.code.upper() if tgt and tgt.system else ""
            if src_code != sys_filter and tgt_code != sys_filter:
                continue

        if clean_q:
            haystack = " ".join(
                filter(
                    None,
                    [
                        src.medical_term if src else "",
                        src.terminology_code if src else "",
                        tgt.medical_term if tgt else "",
                        tgt.terminology_code if tgt else "",
                        m.explanation,
                        m.evidence_reference,
                    ],
                )
            ).lower()
            if clean_q not in haystack:
                continue

        filtered.append(serialize_mapping(m))

    total = len(filtered)
    total_pages = max(1, math.ceil(total / page_size))
    offset = (page - 1) * page_size
    return PaginatedMappingResponse(
        items=filtered[offset : offset + page_size],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def get_mapping_by_id(db: Session, mapping_id: int) -> Optional[MappingItemOut]:
    row = (
        db.query(MappingRelationship)
        .options(
            joinedload(MappingRelationship.source_record).joinedload(TerminologyRecord.system),
            joinedload(MappingRelationship.target_record).joinedload(TerminologyRecord.system),
            joinedload(MappingRelationship.mapping_source),
        )
        .filter(MappingRelationship.id == mapping_id)
        .first()
    )
    return serialize_mapping(row) if row else None


def compare_concepts(db: Session, payload: MappingCompareRequest) -> MappingCompareResponse:
    """
    Transparently compare a term/code between source_system and target_system.
    Never invents official equivalences: if no verified mapping exists, clearly returns unmapped.
    """
    src_sys_code = payload.source_system.strip().upper()
    tgt_sys_code = payload.target_system.strip().upper()
    q_clean = payload.query.strip()

    source_query = (
        db.query(TerminologyRecord)
        .join(TerminologySystem)
        .options(joinedload(TerminologyRecord.system))
        .filter(TerminologySystem.code == src_sys_code)
    )

    if payload.source_code:
        source_record = source_query.filter(
            TerminologyRecord.terminology_code.ilike(payload.source_code.strip())
        ).first()
    else:
        like_pat = f"%{q_clean}%"
        source_record = source_query.filter(
            or_(
                TerminologyRecord.terminology_code.ilike(like_pat),
                TerminologyRecord.medical_term.ilike(like_pat),
                TerminologyRecord.description.ilike(like_pat),
            )
        ).first()

    if not source_record:
        return MappingCompareResponse(
            query=q_clean,
            source_system=src_sys_code,
            target_system=tgt_sys_code,
            matched_source=None,
            matched_target=None,
            mapping_status="unmapped",
            relationship_type="no_equivalent",
            equivalent_found=False,
            explanation=(
                f"No concept matching '{q_clean}' was found in {src_sys_code}. "
                "AYUBridge does not fabricate terminology codes or unverified mappings."
            ),
            evidence_reference="Transparency Guardrail: Concept Not Found",
            source="AYUBridge Mapping Engine",
            is_demo_data=True,
            disclaimer="Illustrative demonstration check; no verified equivalent found.",
            standardized_payload={
                "terminology_name": src_sys_code,
                "medical_term": q_clean,
                "terminology_code": None,
                "mapped_code": None,
                "mapping_status": "unmapped",
                "source": "AYUBridge Mapping Engine",
            },
        )

    # Check outgoing mappings from source_record -> target_system
    outgoing = (
        db.query(MappingRelationship)
        .options(
            joinedload(MappingRelationship.target_record).joinedload(TerminologyRecord.system),
            joinedload(MappingRelationship.mapping_source),
        )
        .filter(MappingRelationship.source_record_id == source_record.id)
        .all()
    )

    best_match: Optional[MappingRelationship] = None
    for m in outgoing:
        if m.target_record and m.target_record.system and m.target_record.system.code.upper() == tgt_sys_code:
            best_match = m
            break
        if m.target_record is None and m.mapping_status == "unmapped":
            best_match = m

    # Also check reverse direction if user compares ICD11-TM2 -> NAMASTE
    reverse_match: Optional[MappingRelationship] = None
    if not best_match:
        incoming = (
            db.query(MappingRelationship)
            .options(
                joinedload(MappingRelationship.source_record).joinedload(TerminologyRecord.system),
                joinedload(MappingRelationship.mapping_source),
            )
            .filter(MappingRelationship.target_record_id == source_record.id)
            .all()
        )
        for m in incoming:
            if m.source_record and m.source_record.system and m.source_record.system.code.upper() == tgt_sys_code:
                reverse_match = m
                break

    if best_match:
        target_rec = best_match.target_record
        status = best_match.mapping_status
        rel_type = best_match.relationship_type
        explanation = best_match.explanation
        evidence = best_match.evidence_reference
        source_name = best_match.mapping_source.name if best_match.mapping_source else "Illustrative Dataset"
        is_demo = best_match.is_demo_data
    elif reverse_match:
        target_rec = reverse_match.source_record
        status = reverse_match.mapping_status
        rel_type = reverse_match.relationship_type
        explanation = f"Reverse lookup: {reverse_match.explanation}"
        evidence = reverse_match.evidence_reference
        source_name = reverse_match.mapping_source.name if reverse_match.mapping_source else "Illustrative Dataset"
        is_demo = reverse_match.is_demo_data
    else:
        target_rec = None
        status = "unmapped"
        rel_type = "no_equivalent"
        explanation = (
            f"No verified equivalent mapping was found between {source_record.terminology_code} "
            f"({src_sys_code}) and {tgt_sys_code}."
        )
        evidence = "Transparency Guardrail: No Verified Mapping Found"
        source_name = source_record.source_reference
        is_demo = source_record.is_demo_data

    equivalent_found = target_rec is not None and status in {"validated", "partial"}
    disclaimer = (
        "Illustrative demonstration mapping only — verify against official Ministry of AYUSH / WHO ICD-11 releases before clinical use."
        if is_demo
        else "Backed by configured external terminology source."
    )

    return MappingCompareResponse(
        query=q_clean,
        source_system=src_sys_code,
        target_system=tgt_sys_code,
        matched_source=_to_concept_summary(source_record),
        matched_target=_to_concept_summary(target_rec) if target_rec else None,
        mapping_status=status,
        relationship_type=rel_type,
        equivalent_found=equivalent_found,
        explanation=explanation,
        evidence_reference=evidence,
        source=source_name,
        is_demo_data=is_demo,
        disclaimer=disclaimer,
        standardized_payload={
            "terminology_name": source_record.system.name if source_record.system else src_sys_code,
            "medical_term": source_record.medical_term,
            "terminology_code": source_record.terminology_code,
            "mapped_code": target_rec.terminology_code if target_rec else None,
            "mapping_status": status,
            "source": source_name,
            "is_demo_data": is_demo,
        },
    )


def create_mapping_record(
    db: Session,
    payload: MappingCreateRequest,
    reviewer_user_id: int,
) -> MappingItemOut:
    source_rec = db.query(TerminologyRecord).filter(TerminologyRecord.id == payload.source_record_id).first()
    if not source_rec:
        raise ValueError("Source terminology record not found.")

    if payload.target_record_id is not None:
        target_rec = db.query(TerminologyRecord).filter(TerminologyRecord.id == payload.target_record_id).first()
        if not target_rec:
            raise ValueError("Target terminology record not found.")
        if payload.source_record_id == payload.target_record_id:
            raise ValueError("Source and target terminology records must be distinct.")

    if payload.mapping_status == "unmapped" and payload.target_record_id is not None:
        raise ValueError("Unmapped status cannot reference a target record.")
    if payload.mapping_status in {"validated", "partial"} and payload.target_record_id is None:
        raise ValueError("Validated or partial mappings require a target terminology record.")

    curated_source = db.query(MappingSource).filter(MappingSource.name == "Curated Administrator Review").first()
    if not curated_source:
        curated_source = MappingSource(
            name="Curated Administrator Review",
            source_type="curated_pilot",
            citation="Reviewed and recorded via AYUBridge Administrator Code Mapping Console.",
            reference_url="",
            is_official=False,
        )
        db.add(curated_source)
        db.flush()

    mapping = MappingRelationship(
        source_record_id=payload.source_record_id,
        target_record_id=payload.target_record_id,
        mapping_source_id=curated_source.id,
        mapping_status=payload.mapping_status,
        relationship_type=payload.relationship_type,
        explanation=payload.explanation.strip(),
        evidence_reference=payload.evidence_reference.strip(),
        is_demo_data=True,
        reviewed_by_user_id=reviewer_user_id,
    )
    db.add(mapping)
    db.commit()
    db.refresh(mapping)
    return get_mapping_by_id(db, mapping.id)  # type: ignore[return-value]
