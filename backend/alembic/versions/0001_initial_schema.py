"""Initial AYUBridge database schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-16
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("organization", sa.String(length=200), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_role", "users", ["role"])

    op.create_table(
        "terminology_systems",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("authority", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("source_url", sa.String(length=500), nullable=False),
        sa.Column("is_demo_data", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_terminology_systems_id", "terminology_systems", ["id"])
    op.create_index("ix_terminology_systems_code", "terminology_systems", ["code"], unique=True)

    op.create_table(
        "terminology_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("system_id", sa.Integer(), sa.ForeignKey("terminology_systems.id", ondelete="CASCADE"), nullable=False),
        sa.Column("terminology_code", sa.String(length=100), nullable=False),
        sa.Column("medical_term", sa.String(length=255), nullable=False),
        sa.Column("native_term", sa.String(length=255), nullable=False),
        sa.Column("system_branch", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("synonyms_json", sa.Text(), nullable=False),
        sa.Column("source_reference", sa.String(length=300), nullable=False),
        sa.Column("source_url", sa.String(length=500), nullable=False),
        sa.Column("is_demo_data", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("is_live_cached", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("cached_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("system_id", "terminology_code", name="uq_system_terminology_code"),
    )
    op.create_index("ix_terminology_records_id", "terminology_records", ["id"])
    op.create_index("ix_terminology_records_system_id", "terminology_records", ["system_id"])
    op.create_index("ix_terminology_records_terminology_code", "terminology_records", ["terminology_code"])
    op.create_index("ix_terminology_records_medical_term", "terminology_records", ["medical_term"])
    op.create_index("ix_terminology_records_system_branch", "terminology_records", ["system_branch"])
    op.create_index("ix_terminology_records_is_demo_data", "terminology_records", ["is_demo_data"])
    op.create_index("ix_term_record_search", "terminology_records", ["terminology_code", "medical_term"])

    op.create_table(
        "mapping_sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("citation", sa.Text(), nullable=False),
        sa.Column("reference_url", sa.String(length=500), nullable=False),
        sa.Column("is_official", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_mapping_sources_id", "mapping_sources", ["id"])
    op.create_index("ix_mapping_sources_name", "mapping_sources", ["name"], unique=True)

    op.create_table(
        "mapping_relationships",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source_record_id", sa.Integer(), sa.ForeignKey("terminology_records.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_record_id", sa.Integer(), sa.ForeignKey("terminology_records.id", ondelete="SET NULL"), nullable=True),
        sa.Column("mapping_source_id", sa.Integer(), sa.ForeignKey("mapping_sources.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("mapping_status", sa.String(length=32), nullable=False),
        sa.Column("relationship_type", sa.String(length=64), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("evidence_reference", sa.String(length=400), nullable=False),
        sa.Column("is_demo_data", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_mapping_relationships_id", "mapping_relationships", ["id"])
    op.create_index("ix_mapping_relationships_source_record_id", "mapping_relationships", ["source_record_id"])
    op.create_index("ix_mapping_relationships_target_record_id", "mapping_relationships", ["target_record_id"])
    op.create_index("ix_mapping_relationships_mapping_source_id", "mapping_relationships", ["mapping_source_id"])
    op.create_index("ix_mapping_relationships_mapping_status", "mapping_relationships", ["mapping_status"])
    op.create_index("ix_mapping_status_source", "mapping_relationships", ["mapping_status", "source_record_id"])

    op.create_table(
        "search_history",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("query_text", sa.String(length=255), nullable=False),
        sa.Column("system_filter", sa.String(length=64), nullable=False),
        sa.Column("status_filter", sa.String(length=32), nullable=False),
        sa.Column("result_count", sa.Integer(), nullable=False),
        sa.Column("data_mode", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_search_history_id", "search_history", ["id"])
    op.create_index("ix_search_history_user_id", "search_history", ["user_id"])
    op.create_index("ix_search_history_query_text", "search_history", ["query_text"])
    op.create_index("ix_search_history_created_at", "search_history", ["created_at"])

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("resource_type", sa.String(length=100), nullable=False),
        sa.Column("resource_id", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("ip_address", sa.String(length=64), nullable=False),
        sa.Column("details_json", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_audit_logs_id", "audit_logs", ["id"])
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])

    op.create_table(
        "api_activity",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("method", sa.String(length=16), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("client_ip", sa.String(length=64), nullable=False),
        sa.Column("user_agent", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_api_activity_id", "api_activity", ["id"])
    op.create_index("ix_api_activity_user_id", "api_activity", ["user_id"])
    op.create_index("ix_api_activity_path", "api_activity", ["path"])
    op.create_index("ix_api_activity_status_code", "api_activity", ["status_code"])
    op.create_index("ix_api_activity_created_at", "api_activity", ["created_at"])


def downgrade() -> None:
    op.drop_table("api_activity")
    op.drop_table("audit_logs")
    op.drop_table("search_history")
    op.drop_table("mapping_relationships")
    op.drop_table("mapping_sources")
    op.drop_table("terminology_records")
    op.drop_table("terminology_systems")
    op.drop_table("users")
