from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models import MappingRelationship, TerminologyRecord

router = APIRouter(tags=["Health"])


@router.get("/health", summary="API & Database Health Check")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    record_count = db.query(TerminologyRecord).count() if db_ok else 0
    mapping_count = db.query(MappingRelationship).count() if db_ok else 0

    return {
        "status": "healthy" if db_ok else "degraded",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": {
            "connected": db_ok,
            "terminology_records": record_count,
            "mapping_relationships": mapping_count,
        },
        "integrations": {
            "who_icd11_mode": "live_ready" if settings.who_live_configured else "demo_mode",
            "namaste_mode": "configured_dataset" if settings.NAMASTE_DATASET_PATH else "illustrative_demo_dataset",
        },
        "phi_storage": "none",
    }
