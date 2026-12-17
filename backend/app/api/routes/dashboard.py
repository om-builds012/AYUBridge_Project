from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import MappingRelationship, SearchHistory, TerminologyRecord, TerminologySystem, User
from app.schemas.mapping import DashboardStatsResponse, RecentActivityItem, RecentSearchItem

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    total_records = db.query(TerminologyRecord).count()
    namaste_records = (
        db.query(TerminologyRecord)
        .join(TerminologySystem)
        .filter(TerminologySystem.code == "NAMASTE")
        .count()
    )
    icd11_tm2_records = (
        db.query(TerminologyRecord)
        .join(TerminologySystem)
        .filter(TerminologySystem.code == "ICD11-TM2")
        .count()
    )

    validated = db.query(MappingRelationship).filter(MappingRelationship.mapping_status == "validated").count()
    partial = db.query(MappingRelationship).filter(MappingRelationship.mapping_status == "partial").count()
    unmapped = db.query(MappingRelationship).filter(MappingRelationship.mapping_status == "unmapped").count()
    unverified = db.query(MappingRelationship).filter(MappingRelationship.mapping_status == "unverified").count()
    total_mappings = validated + partial + unmapped + unverified

    coverage = round(((validated + partial) / total_mappings) * 100.0, 1) if total_mappings > 0 else 0.0

    recent_searches_rows = db.query(SearchHistory).order_by(desc(SearchHistory.created_at)).limit(8).all()
    recent_searches = [
        RecentSearchItem(
            id=row.id,
            query_text=row.query_text,
            system_filter=row.system_filter,
            status_filter=row.status_filter,
            result_count=row.result_count,
            data_mode=row.data_mode,
            created_at=row.created_at,
        )
        for row in recent_searches_rows
    ]

    recent_mapping_rows = (
        db.query(MappingRelationship)
        .options(
            joinedload(MappingRelationship.source_record),
            joinedload(MappingRelationship.target_record),
            joinedload(MappingRelationship.mapping_source),
        )
        .order_by(desc(MappingRelationship.updated_at))
        .limit(8)
        .all()
    )
    recent_activities = [
        RecentActivityItem(
            id=m.id,
            terminology_code=m.source_record.terminology_code if m.source_record else "UNKNOWN",
            medical_term=m.source_record.medical_term if m.source_record else "Unknown",
            mapped_code=m.target_record.terminology_code if m.target_record else None,
            mapping_status=m.mapping_status,
            source=m.mapping_source.name if m.mapping_source else "Unknown",
            updated_at=m.updated_at,
        )
        for m in recent_mapping_rows
    ]

    data_mode = "live_and_demo" if settings.who_live_configured else "demo"
    return DashboardStatsResponse(
        total_terminology_records=total_records,
        namaste_records=namaste_records,
        icd11_tm2_records=icd11_tm2_records,
        total_mappings=total_mappings,
        validated_mappings=validated,
        partial_mappings=partial,
        unmapped_terms=unmapped,
        unverified_mappings=unverified,
        mapping_coverage_percent=coverage,
        recent_searches=recent_searches,
        recent_mapping_activities=recent_activities,
        data_mode=data_mode,
    )
