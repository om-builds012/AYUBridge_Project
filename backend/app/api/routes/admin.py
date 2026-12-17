import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.database import get_db
from app.models import ApiActivity, AuditLog, User

router = APIRouter(prefix="/admin", tags=["Security & Audit"])


@router.get("/audit-logs")
def get_audit_logs(
    limit: int = Query(default=30, ge=1, le=200),
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit).all()
    items = []
    for row in rows:
        try:
            details = json.loads(row.details_json)
        except ValueError:
            details = {}
        items.append(
            {
                "id": row.id,
                "user_id": row.user_id,
                "action": row.action,
                "resource_type": row.resource_type,
                "resource_id": row.resource_id,
                "status": row.status,
                "ip_address": row.ip_address,
                "details": details,
                "created_at": row.created_at,
            }
        )
    return {"items": items, "total": len(items)}


@router.get("/api-activity")
def get_api_activity(
    limit: int = Query(default=30, ge=1, le=200),
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rows = db.query(ApiActivity).order_by(desc(ApiActivity.created_at)).limit(limit).all()
    return {
        "items": [
            {
                "id": row.id,
                "user_id": row.user_id,
                "method": row.method,
                "path": row.path,
                "status_code": row.status_code,
                "latency_ms": row.latency_ms,
                "client_ip": row.client_ip,
                "created_at": row.created_at,
            }
            for row in rows
        ],
        "total": len(rows),
    }
