-- AYUBridge PostgreSQL Normalized Schema Reference
-- Managed in production via Alembic migrations (`alembic upgrade head`).
-- Note: Zero real patient PHI/PII is stored in this interoperability layer.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    organization VARCHAR(200) NOT NULL DEFAULT 'Independent Practitioner',
    role VARCHAR(32) NOT NULL DEFAULT 'user',
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS terminology_systems (
    id SERIAL PRIMARY KEY,
    code VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    version VARCHAR(64) NOT NULL,
    authority VARCHAR(200) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    source_url VARCHAR(500) NOT NULL DEFAULT '',
    is_demo_data BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS terminology_records (
    id SERIAL PRIMARY KEY,
    system_id INTEGER NOT NULL REFERENCES terminology_systems(id) ON DELETE CASCADE,
    terminology_code VARCHAR(100) NOT NULL,
    medical_term VARCHAR(255) NOT NULL,
    native_term VARCHAR(255) NOT NULL DEFAULT '',
    system_branch VARCHAR(120) NOT NULL DEFAULT 'General',
    description TEXT NOT NULL DEFAULT '',
    synonyms_json TEXT NOT NULL DEFAULT '[]',
    source_reference VARCHAR(300) NOT NULL,
    source_url VARCHAR(500) NOT NULL DEFAULT '',
    is_demo_data BOOLEAN NOT NULL DEFAULT TRUE,
    is_live_cached BOOLEAN NOT NULL DEFAULT FALSE,
    cached_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_system_terminology_code UNIQUE (system_id, terminology_code)
);

CREATE TABLE IF NOT EXISTS mapping_sources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL UNIQUE,
    source_type VARCHAR(64) NOT NULL DEFAULT 'illustrative_dataset',
    citation TEXT NOT NULL,
    reference_url VARCHAR(500) NOT NULL DEFAULT '',
    is_official BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS mapping_relationships (
    id SERIAL PRIMARY KEY,
    source_record_id INTEGER NOT NULL REFERENCES terminology_records(id) ON DELETE CASCADE,
    target_record_id INTEGER REFERENCES terminology_records(id) ON DELETE SET NULL,
    mapping_source_id INTEGER NOT NULL REFERENCES mapping_sources(id) ON DELETE RESTRICT,
    mapping_status VARCHAR(32) NOT NULL CHECK (mapping_status IN ('validated', 'partial', 'unmapped', 'unverified')),
    relationship_type VARCHAR(64) NOT NULL DEFAULT 'no_equivalent',
    explanation TEXT NOT NULL DEFAULT '',
    evidence_reference VARCHAR(400) NOT NULL DEFAULT '',
    is_demo_data BOOLEAN NOT NULL DEFAULT TRUE,
    reviewed_by_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS search_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    query_text VARCHAR(255) NOT NULL,
    system_filter VARCHAR(64) NOT NULL DEFAULT 'ALL',
    status_filter VARCHAR(32) NOT NULL DEFAULT 'ALL',
    result_count INTEGER NOT NULL DEFAULT 0,
    data_mode VARCHAR(32) NOT NULL DEFAULT 'demo',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(100) NOT NULL,
    resource_id VARCHAR(100) NOT NULL DEFAULT '',
    status VARCHAR(32) NOT NULL DEFAULT 'success',
    ip_address VARCHAR(64) NOT NULL DEFAULT 'unknown',
    details_json TEXT NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS api_activity (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    method VARCHAR(16) NOT NULL,
    path VARCHAR(255) NOT NULL,
    status_code INTEGER NOT NULL,
    latency_ms INTEGER NOT NULL DEFAULT 0,
    client_ip VARCHAR(64) NOT NULL DEFAULT 'unknown',
    user_agent VARCHAR(255) NOT NULL DEFAULT '',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
