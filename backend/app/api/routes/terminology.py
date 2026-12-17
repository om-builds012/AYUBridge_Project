from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user
from app.core.database import get_db
from app.models import TerminologySystem, User
from app.schemas.terminology import PaginatedTerminologyResponse, TerminologyDetailOut, TerminologySystemOut
from app.services.audit import record_search_history
from app.services.terminology_service import get_terminology_detail, search_terminology_records

router = APIRouter(prefix="/terminology", tags=["Terminology Search"])


@router.get("/systems", response_model=List[TerminologySystemOut])
def list_terminology_systems(db: Session = Depends(get_db)):
    systems = db.query(TerminologySystem).order_by(TerminologySystem.code.asc()).all()
    return [TerminologySystemOut.model_validate(s) for s in systems]


@router.get("/search", response_model=PaginatedTerminologyResponse)
def search_terminology(
    q: str = Query(default="", max_length=200, description="Search by medical term, code, or description"),
    system: str = Query(default="ALL", max_length=64, description="Filter by system code: ALL, NAMASTE, ICD11-TM2"),
    mapping_status: str = Query(
        default="ALL",
        max_length=32,
        description="Filter by mapping status: ALL, validated, partial, unmapped, unverified",
    ),
    branch: str = Query(default="ALL", max_length=120, description="Filter by branch (e.g., Ayurveda, Siddha, Unani)"),
    sort_by: str = Query(default="medical_term", pattern="^(medical_term|terminology_code|system_branch|created_at)$"),
    sort_dir: str = Query(default="asc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1, le=500),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    optional_user: Optional[User] = Depends(get_optional_user),
):
    result = search_terminology_records(
        db,
        q=q,
        system=system,
        mapping_status=mapping_status,
        branch=branch,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        page_size=page_size,
    )
    if q.strip():
        record_search_history(
            db,
            query_text=q,
            system_filter=system,
            status_filter=mapping_status,
            result_count=result.total,
            data_mode=result.data_mode,
            user_id=optional_user.id if optional_user else None,
        )
    return result


@router.get("/{record_id}", response_model=TerminologyDetailOut)
def get_terminology_item(record_id: int, db: Session = Depends(get_db)):
    detail = get_terminology_detail(db, record_id)
    if not detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Terminology record with ID {record_id} was not found.",
        )
    return detail
