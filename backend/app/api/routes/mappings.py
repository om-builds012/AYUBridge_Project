from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user, require_admin
from app.core.database import get_db
from app.models import User
from app.schemas.mapping import (
    MappingCompareRequest,
    MappingCompareResponse,
    MappingCreateRequest,
    MappingItemOut,
    PaginatedMappingResponse,
)
from app.services.audit import record_audit_log
from app.services.mapping_service import (
    compare_concepts,
    create_mapping_record,
    get_mapping_by_id,
    search_mappings,
)

router = APIRouter(prefix="/mappings", tags=["Code Mapping Engine"])


@router.get("/search", response_model=PaginatedMappingResponse)
def search_mapping_relationships(
    q: str = Query(default="", max_length=200),
    status_filter: str = Query(
        default="ALL",
        alias="status",
        max_length=32,
        description="Filter by status: ALL, validated, partial, unmapped, unverified",
    ),
    source_system: str = Query(default="ALL", max_length=64),
    page: int = Query(default=1, ge=1, le=500),
    page_size: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return search_mappings(
        db,
        q=q,
        status=status_filter,
        source_system=source_system,
        page=page,
        page_size=page_size,
    )


@router.post("/compare", response_model=MappingCompareResponse)
def compare_terminology_mapping(
    payload: MappingCompareRequest,
    request: Request,
    db: Session = Depends(get_db),
    optional_user: Optional[User] = Depends(get_optional_user),
):
    result = compare_concepts(db, payload)
    client_ip = request.client.host if request.client else "unknown"
    record_audit_log(
        db,
        action="MAPPING_COMPARE",
        resource_type="mapping_engine",
        resource_id=result.matched_source.terminology_code if result.matched_source else payload.query,
        status="success",
        user_id=optional_user.id if optional_user else None,
        ip_address=client_ip,
        details={
            "source_system": payload.source_system,
            "target_system": payload.target_system,
            "mapping_status": result.mapping_status,
        },
    )
    return result


@router.get("/{mapping_id}", response_model=MappingItemOut)
def get_mapping_detail(mapping_id: int, db: Session = Depends(get_db)):
    item = get_mapping_by_id(db, mapping_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mapping relationship with ID {mapping_id} was not found.",
        )
    return item


@router.post("", response_model=MappingItemOut, status_code=status.HTTP_201_CREATED)
def create_mapping(
    payload: MappingCreateRequest,
    request: Request,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    try:
        created = create_mapping_record(db, payload, reviewer_user_id=admin_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    client_ip = request.client.host if request.client else "unknown"
    record_audit_log(
        db,
        action="MAPPING_CREATE",
        resource_type="mapping_relationship",
        resource_id=str(created.id),
        status="success",
        user_id=admin_user.id,
        ip_address=client_ip,
        details={"mapping_status": created.mapping_status, "code": created.terminology_code},
    )
    return created
