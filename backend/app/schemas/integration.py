from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class WhoIntegrationStatusOut(BaseModel):
    configured: bool
    mode: str
    api_base_url: str
    release_id: str
    linearization: str
    configuration_instructions: List[str]


class WhoSearchItemOut(BaseModel):
    terminology_name: str = "WHO ICD-11"
    terminology_code: str
    medical_term: str
    chapter: str = "26 (TM2)"
    mapped_code: Optional[str] = None
    mapping_status: str = "unmapped"
    source: str
    source_url: str = ""
    is_live_api: bool
    is_demo_data: bool
    score: Optional[float] = None


class WhoSearchResponse(BaseModel):
    query: str
    mode: str
    is_live_api: bool
    cached: bool = False
    warning: Optional[str] = None
    results: List[WhoSearchItemOut]


class NamasteIntegrationStatusOut(BaseModel):
    dataset_path_configured: bool
    dataset_path: Optional[str] = None
    allow_demo_dataset: bool
    total_namaste_records: int
    mode: str
    supported_formats: List[str] = ["CSV", "JSON"]


class NamasteImportResult(BaseModel):
    imported_count: int
    updated_count: int
    skipped_duplicates: int
    invalid_rows: List[str] = []
    source_reference: str
    is_demo_data: bool


class IntegrationStatusResponse(BaseModel):
    who_icd11: WhoIntegrationStatusOut
    namaste: NamasteIntegrationStatusOut
    standards_notice: str


class EmrExchangeRequest(BaseModel):
    emr_system_name: str = Field(..., min_length=2, max_length=120)
    encounter_reference: str = Field(..., min_length=2, max_length=64, description="Non-PHI synthetic encounter ID")
    terminology_code: str = Field(..., min_length=2, max_length=100)
    include_target_mapping: bool = True


class EmrExchangeResponse(BaseModel):
    emr_system_name: str
    encounter_reference: str
    phi_stored: bool = False
    exchange_timestamp: datetime
    interoperability_payload: Dict[str, Any]
    standards_disclaimer: str
