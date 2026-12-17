from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class TerminologySystemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    version: str
    authority: str
    description: str
    source_url: str
    is_demo_data: bool


class TerminologyItemOut(BaseModel):
    id: int
    terminology_name: str
    system_code: str
    medical_term: str
    native_term: str = ""
    system_branch: str
    terminology_code: str
    mapped_code: Optional[str] = None
    mapped_term: Optional[str] = None
    mapping_status: str
    source: str
    source_url: str = ""
    description: str = ""
    synonyms: List[str] = []
    is_demo_data: bool = True
    is_live_api: bool = False
    disclaimer: str = "Illustrative demonstration record, not an official clinical directive."


class MappingSummaryOut(BaseModel):
    id: int
    mapping_status: str
    relationship_type: str
    target_system: Optional[str] = None
    target_code: Optional[str] = None
    target_term: Optional[str] = None
    explanation: str
    evidence_reference: str
    source_name: str
    is_demo_data: bool


class TerminologyDetailOut(TerminologyItemOut):
    created_at: datetime
    updated_at: datetime
    mappings: List[MappingSummaryOut] = []


class PaginatedTerminologyResponse(BaseModel):
    items: List[TerminologyItemOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    data_mode: str = "demo"
    disclaimer: str = (
        "Local demonstration dataset active unless live WHO ICD-11 / official NAMASTE dataset is configured."
    )
