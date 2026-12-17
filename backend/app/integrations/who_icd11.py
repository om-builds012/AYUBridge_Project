import json
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

import httpx
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import TerminologyRecord, TerminologySystem
from app.schemas.integration import WhoIntegrationStatusOut, WhoSearchItemOut, WhoSearchResponse


class WhoIcd11Client:
    """
    Configurable WHO ICD-11 API integration service (including TM2 Chapter 26 filtering).
    Follows WHO ICD-11 REST API v2 OAuth2 Client Credentials specification.
    When credentials are not configured, clearly operates in Demonstration Mode.
    """

    def __init__(self) -> None:
        self._access_token: Optional[str] = None
        self._token_expires_at: float = 0.0
        self._search_cache: Dict[str, Tuple[float, List[WhoSearchItemOut]]] = {}

    def get_status(self) -> WhoIntegrationStatusOut:
        settings = get_settings()
        return WhoIntegrationStatusOut(
            configured=settings.who_live_configured,
            mode="live_ready" if settings.who_live_configured else "demo_mode",
            api_base_url=settings.WHO_ICD11_API_BASE_URL,
            release_id=settings.WHO_ICD11_RELEASE_ID,
            linearization=settings.WHO_ICD11_LINEARIZATION,
            configuration_instructions=[
                "1. Register an application at https://icd.who.int/icdapi to obtain Client ID and Client Secret.",
                "2. Set WHO_ICD11_CLIENT_ID and WHO_ICD11_CLIENT_SECRET in your .env file.",
                "3. Restart the AYUBridge FastAPI backend; live WHO API calls will automatically activate.",
                "4. Without credentials, AYUBridge transparently serves clearly labelled demonstration data.",
            ],
        )

    @staticmethod
    def _strip_html(text: str) -> str:
        return re.sub(r"<[^>]+>", "", text or "").strip()

    async def _get_oauth_token(self) -> str:
        settings = get_settings()
        now = time.time()
        if self._access_token and now < (self._token_expires_at - 30):
            return self._access_token

        async with httpx.AsyncClient(timeout=settings.WHO_ICD11_TIMEOUT_SECONDS) as client:
            response = await client.post(
                settings.WHO_ICD11_TOKEN_URL,
                data={
                    "client_id": settings.WHO_ICD11_CLIENT_ID,
                    "client_secret": settings.WHO_ICD11_CLIENT_SECRET,
                    "scope": "icdapi_access",
                    "grant_type": "client_credentials",
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            if response.status_code == 429:
                raise RuntimeError("WHO OAuth2 endpoint rate limit reached (HTTP 429).")
            response.raise_for_status()
            token_data = response.json()
            self._access_token = token_data["access_token"]
            expires_in = int(token_data.get("expires_in", 3600))
            self._token_expires_at = now + expires_in
            return self._access_token

    def _demo_search(self, db: Session, query: str) -> List[WhoSearchItemOut]:
        like_pat = f"%{query.strip()}%"
        rows = (
            db.query(TerminologyRecord)
            .join(TerminologySystem)
            .filter(TerminologySystem.code == "ICD11-TM2")
            .filter(
                or_(
                    TerminologyRecord.medical_term.ilike(like_pat),
                    TerminologyRecord.terminology_code.ilike(like_pat),
                    TerminologyRecord.description.ilike(like_pat),
                )
            )
            .limit(15)
            .all()
        )
        return [
            WhoSearchItemOut(
                terminology_name="WHO ICD-11 TM2 (Illustrative Demo)",
                terminology_code=row.terminology_code,
                medical_term=row.medical_term,
                chapter="26 (TM2 Demo)",
                mapped_code=None,
                mapping_status="demo_placeholder",
                source=row.source_reference,
                source_url=row.source_url,
                is_live_api=False,
                is_demo_data=True,
            )
            for row in rows
        ]

    def _cache_live_results_in_db(self, db: Session, items: List[WhoSearchItemOut]) -> None:
        tm2_sys = db.query(TerminologySystem).filter(TerminologySystem.code == "ICD11-TM2").first()
        if not tm2_sys:
            return
        now = datetime.now(timezone.utc)
        for item in items[:10]:
            if not item.terminology_code or item.terminology_code == "UNSPECIFIED":
                continue
            existing = (
                db.query(TerminologyRecord)
                .filter(
                    TerminologyRecord.system_id == tm2_sys.id,
                    TerminologyRecord.terminology_code == item.terminology_code,
                )
                .first()
            )
            if not existing:
                db.add(
                    TerminologyRecord(
                        system_id=tm2_sys.id,
                        terminology_code=item.terminology_code[:100],
                        medical_term=item.medical_term[:255],
                        native_term="",
                        system_branch=f"WHO Chapter {item.chapter}"[:120],
                        description="Permitted cached metadata retrieved from official WHO ICD-11 API.",
                        synonyms_json=json.dumps([]),
                        source_reference="WHO ICD-11 API v2 (Live Cached)",
                        source_url=item.source_url[:500],
                        is_demo_data=False,
                        is_live_cached=True,
                        cached_at=now,
                    )
                )
        db.commit()

    async def search(
        self,
        db: Session,
        query: str,
        *,
        chapter_filter: str = "26",
    ) -> WhoSearchResponse:
        settings = get_settings()
        clean_q = query.strip()
        cache_key = f"{clean_q.lower()}::{chapter_filter}"

        if not settings.who_live_configured:
            demo_results = self._demo_search(db, clean_q)
            return WhoSearchResponse(
                query=clean_q,
                mode="demo_mode",
                is_live_api=False,
                cached=False,
                warning=(
                    "WHO ICD-11 API credentials are not configured. "
                    "Showing clearly labelled illustrative demonstration records."
                ),
                results=demo_results,
            )

        now = time.time()
        cached_entry = self._search_cache.get(cache_key)
        if cached_entry and now < cached_entry[0]:
            return WhoSearchResponse(
                query=clean_q,
                mode="live_who_api",
                is_live_api=True,
                cached=True,
                results=cached_entry[1],
            )

        try:
            token = await self._get_oauth_token()
            search_url = (
                f"{settings.WHO_ICD11_API_BASE_URL.rstrip('/')}/release/11/"
                f"{settings.WHO_ICD11_RELEASE_ID}/{settings.WHO_ICD11_LINEARIZATION}/search"
            )
            params: Dict[str, str] = {
                "q": clean_q,
                "useFlexisearch": "true",
                "flatResults": "true",
            }
            if chapter_filter:
                params["chapterFilter"] = chapter_filter

            async with httpx.AsyncClient(timeout=settings.WHO_ICD11_TIMEOUT_SECONDS) as client:
                resp = await client.get(
                    search_url,
                    params=params,
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Accept": "application/json",
                        "Accept-Language": "en",
                        "API-Version": "v2",
                    },
                )
                if resp.status_code == 429:
                    raise RuntimeError("WHO ICD-11 API rate limit exceeded (HTTP 429).")
                resp.raise_for_status()
                payload = resp.json()

            entities = payload.get("destinationEntities", [])
            live_items: List[WhoSearchItemOut] = []
            for entity in entities[:15]:
                code = entity.get("theCode") or "UNSPECIFIED"
                title = self._strip_html(entity.get("title", "Untitled WHO Concept"))
                chapter = str(entity.get("chapter") or chapter_filter or "ICD-11")
                entity_id = str(entity.get("id") or "")
                live_items.append(
                    WhoSearchItemOut(
                        terminology_name="WHO ICD-11 (Live API)",
                        terminology_code=code,
                        medical_term=title,
                        chapter=chapter,
                        mapped_code=None,
                        mapping_status="live_unmapped",
                        source=f"WHO ICD-11 API ({settings.WHO_ICD11_RELEASE_ID})",
                        source_url=entity_id,
                        is_live_api=True,
                        is_demo_data=False,
                        score=entity.get("score"),
                    )
                )

            self._search_cache[cache_key] = (now + settings.WHO_ICD11_CACHE_TTL_SECONDS, live_items)
            self._cache_live_results_in_db(db, live_items)

            return WhoSearchResponse(
                query=clean_q,
                mode="live_who_api",
                is_live_api=True,
                cached=False,
                results=live_items,
            )
        except Exception as exc:
            # Never fabricate live API success; transparently fall back and expose the exact error.
            demo_results = self._demo_search(db, clean_q)
            return WhoSearchResponse(
                query=clean_q,
                mode="demo_fallback_on_error",
                is_live_api=False,
                cached=False,
                warning=f"Live WHO ICD-11 API call failed ({exc}). Displaying local demonstration records.",
                results=demo_results,
            )


who_icd11_client = WhoIcd11Client()
