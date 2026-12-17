import json
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.models import AuditLog, SearchHistory


def record_audit_log(
    db: Session,
    *,
    action: str,
    resource_type: str,
    resource_id: str = "",
    status: str = "success",
    user_id: Optional[int] = None,
    ip_address: str = "unknown",
    details: Optional[Dict[str, Any]] = None,
) -> None:
    """Persist an audit trail event without storing sensitive credentials or PHI."""
    entry = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id),
        status=status,
        ip_address=ip_address,
        details_json=json.dumps(details or {}, default=str),
    )
    db.add(entry)
    db.commit()


def record_search_history(
    db: Session,
    *,
    query_text: str,
    system_filter: str,
    status_filter: str,
    result_count: int,
    data_mode: str,
    user_id: Optional[int] = None,
) -> None:
    """Log terminology search queries for dashboard observability."""
    clean_query = query_text.strip()
    if not clean_query:
        return
    entry = SearchHistory(
        user_id=user_id,
        query_text=clean_query[:255],
        system_filter=system_filter[:64],
        status_filter=status_filter[:32],
        result_count=result_count,
        data_mode=data_mode[:32],
    )
    db.add(entry)
    db.commit()
