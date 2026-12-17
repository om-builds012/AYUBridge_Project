from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    organization: Mapped[str] = mapped_column(String(200), default="Independent Practitioner", nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="user", nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    searches = relationship("SearchHistory", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")


class TerminologySystem(Base):
    __tablename__ = "terminology_systems"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    version: Mapped[str] = mapped_column(String(64), default="Illustrative-2026", nullable=False)
    authority: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    is_demo_data: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    records = relationship("TerminologyRecord", back_populates="system", cascade="all, delete-orphan")


class TerminologyRecord(Base):
    __tablename__ = "terminology_records"
    __table_args__ = (
        UniqueConstraint("system_id", "terminology_code", name="uq_system_terminology_code"),
        Index("ix_term_record_search", "terminology_code", "medical_term"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    system_id: Mapped[int] = mapped_column(ForeignKey("terminology_systems.id", ondelete="CASCADE"), nullable=False, index=True)
    terminology_code: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    medical_term: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    native_term: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    system_branch: Mapped[str] = mapped_column(String(120), default="General", nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    synonyms_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    source_reference: Mapped[str] = mapped_column(String(300), nullable=False)
    source_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    is_demo_data: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    is_live_cached: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cached_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    system = relationship("TerminologySystem", back_populates="records")
    outgoing_mappings = relationship(
        "MappingRelationship",
        foreign_keys="MappingRelationship.source_record_id",
        back_populates="source_record",
        cascade="all, delete-orphan",
    )
    incoming_mappings = relationship(
        "MappingRelationship",
        foreign_keys="MappingRelationship.target_record_id",
        back_populates="target_record",
    )


class MappingSource(Base):
    __tablename__ = "mapping_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), default="illustrative_dataset", nullable=False)
    citation: Mapped[str] = mapped_column(Text, nullable=False)
    reference_url: Mapped[str] = mapped_column(String(500), default="", nullable=False)
    is_official: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    mappings = relationship("MappingRelationship", back_populates="mapping_source")


class MappingRelationship(Base):
    __tablename__ = "mapping_relationships"
    __table_args__ = (
        Index("ix_mapping_status_source", "mapping_status", "source_record_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    source_record_id: Mapped[int] = mapped_column(ForeignKey("terminology_records.id", ondelete="CASCADE"), nullable=False, index=True)
    target_record_id: Mapped[int | None] = mapped_column(ForeignKey("terminology_records.id", ondelete="SET NULL"), nullable=True, index=True)
    mapping_source_id: Mapped[int] = mapped_column(ForeignKey("mapping_sources.id", ondelete="RESTRICT"), nullable=False, index=True)
    mapping_status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # validated | partial | unmapped | unverified
    relationship_type: Mapped[str] = mapped_column(String(64), default="no_equivalent", nullable=False)  # equivalent | broader | narrower | related | no_equivalent
    explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    evidence_reference: Mapped[str] = mapped_column(String(400), default="", nullable=False)
    is_demo_data: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    source_record = relationship("TerminologyRecord", foreign_keys=[source_record_id], back_populates="outgoing_mappings")
    target_record = relationship("TerminologyRecord", foreign_keys=[target_record_id], back_populates="incoming_mappings")
    mapping_source = relationship("MappingSource", back_populates="mappings")
    reviewed_by = relationship("User", foreign_keys=[reviewed_by_user_id])


class SearchHistory(Base):
    __tablename__ = "search_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    query_text: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    system_filter: Mapped[str] = mapped_column(String(64), default="ALL", nullable=False)
    status_filter: Mapped[str] = mapped_column(String(32), default="ALL", nullable=False)
    result_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    data_mode: Mapped[str] = mapped_column(String(32), default="demo", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="searches")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(100), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(100), default="", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="success", nullable=False)
    ip_address: Mapped[str] = mapped_column(String(64), default="unknown", nullable=False)
    details_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="audit_logs")


class ApiActivity(Base):
    __tablename__ = "api_activity"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    method: Mapped[str] = mapped_column(String(16), nullable=False)
    path: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    status_code: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    client_ip: Mapped[str] = mapped_column(String(64), default="unknown", nullable=False)
    user_agent: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
