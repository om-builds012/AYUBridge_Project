from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class MappingConceptSummary(BaseModel):
    id: int
    system_code: str
    terminology_name: str
    terminology_code: str
    medical_term: str
    native_term: str = ""
    system_branch: str
    description: str
    source_reference: str
    is_demo_data: bool


class MappingItemOut(BaseModel):
    id: int
    terminology_name: str
    medical_term: str
    terminology_code: str
    mapped_code: Optional[str] = None
    mapped_term: Optional[str] = None
    target_system_code: Optional[str] = None
    mapping_status: str
    relationship_type: str
    explanation: str
    evidence_reference: str
    source: str
    source_type: str
    is_official: bool
    is_demo_data: bool
    source_concept: MappingConceptSummary
    target_concept: Optional[MappingConceptSummary] = None
    created_at: datetime
    updated_at: datetime


class PaginatedMappingResponse(BaseModel):
    items: List[MappingItemOut]
    total: int
    page: int
    page_size: int
    total_pages: int


class MappingCompareRequest(BaseModel):
    source_system: str = Field(..., min_length=2, max_length=64)
    target_system: str = Field(..., min_length=2, max_length=64)
    query: str = Field(..., min_length=1, max_length=200)
    source_code: Optional[str] = Field(default=None, max_length=100)


class MappingCompareResponse(BaseModel):
    query: str
    source_system: str
    target_system: str
    matched_source: Optional[MappingConceptSummary] = None
    matched_target: Optional[MappingConceptSummary] = None
    mapping_status: str
    relationship_type: str
    equivalent_found: bool
    explanation: str
    evidence_reference: str
    source: str
    is_demo_data: bool
    disclaimer: str
    standardized_payload: Dict[str, Optional[str] | bool]


class MappingCreateRequest(BaseModel):
    source_record_id: int
    target_record_id: Optional[int] = None
    mapping_status: str = Field(..., pattern="^(validated|partial|unmapped|unverified)$")
    relationship_type: str = Field(..., pattern="^(equivalent|broader|narrower|related|no_equivalent)$")
    explanation: str = Field(..., min_length=10, max_length=2000)
    evidence_reference: str = Field(..., min_length=3, max_length=400)


class RecentSearchItem(BaseModel):
    id: int
    query_text: str
    system_filter: str
    status_filter: str
    result_count: int
    data_mode: str
    created_at: datetime


class RecentActivityItem(BaseModel):
    id: int
    terminology_code: str
    medical_term: str
    mapped_code: Optional[str]
    mapping_status: str
    source: str
    updated_at: datetime


class DashboardStatsResponse(BaseModel):
    total_terminology_records: int
    namaste_records: int
    icd11_tm2_records: int
    total_mappings: int
    validated_mappings: int
    partial_mappings: int
    unmapped_terms: int
    unverified_mappings: int
    mapping_coverage_percent: float
    recent_searches: List[RecentSearchItem]
    recent_mapping_activities: List[RecentActivityItem]
    data_mode: str
