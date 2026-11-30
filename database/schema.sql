
CREATE SCHEMA IF NOT EXISTS ra_intelligence;

-- =====================================================
-- 1. STAGING AAA USAGE
-- =====================================================

CREATE TABLE IF NOT EXISTS ra_intelligence.stg_aaa_usage (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    service_id VARCHAR(30) NOT NULL,
    usage_date DATE NOT NULL,
    volume_mb NUMERIC(20,4) NOT NULL CHECK (volume_mb >= 0),
    source_file VARCHAR(255),
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 2. STAGING BILLING USAGE
-- =====================================================

CREATE TABLE IF NOT EXISTS ra_intelligence.stg_billing_usage (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    service_id VARCHAR(30) NOT NULL,
    usage_date DATE NOT NULL,
    volume_mb NUMERIC(20,4) NOT NULL CHECK (volume_mb >= 0),
    source_file VARCHAR(255),
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 3. REVENUE ASSURANCE CONTROL RUN
-- =====================================================

CREATE TABLE IF NOT EXISTS ra_intelligence.ra_control_run (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    control_code VARCHAR(20) NOT NULL,
    execution_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'RUNNING',
    total_records INTEGER DEFAULT 0,
    conform_records INTEGER DEFAULT 0,
    anomaly_records INTEGER DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP
);

-- =====================================================
-- 4. REVENUE ASSURANCE CONTROL RESULT
-- =====================================================

CREATE TABLE IF NOT EXISTS ra_intelligence.ra_control_result (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id BIGINT NOT NULL
        REFERENCES ra_intelligence.ra_control_run(id),
    service_id VARCHAR(30) NOT NULL,
    usage_date DATE NOT NULL,
    aaa_volume_mb NUMERIC(20,4),
    billing_volume_mb NUMERIC(20,4),
    volume_difference_mb NUMERIC(20,4),
    aaa_record_count INTEGER DEFAULT 0,
    billing_record_count INTEGER DEFAULT 0,
    status VARCHAR(30) NOT NULL,
    severity VARCHAR(20) DEFAULT 'NONE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 5. INDEXES
-- =====================================================

CREATE INDEX IF NOT EXISTS idx_aaa_usage_date_service
ON ra_intelligence.stg_aaa_usage(usage_date, service_id);

CREATE INDEX IF NOT EXISTS idx_billing_usage_date_service
ON ra_intelligence.stg_billing_usage(usage_date, service_id);

CREATE INDEX IF NOT EXISTS idx_control_result_run
ON ra_intelligence.ra_control_result(run_id);

CREATE INDEX IF NOT EXISTS idx_control_result_severity
ON ra_intelligence.ra_control_result(severity);

CREATE INDEX IF NOT EXISTS idx_control_run_execution_date
ON ra_intelligence.ra_control_run(execution_date);


CREATE TABLE IF NOT EXISTS ra_intelligence.ingestion_file (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_type VARCHAR(20) NOT NULL,
    source_file VARCHAR(255) NOT NULL,
    file_hash VARCHAR(64) NOT NULL,
    total_records INTEGER DEFAULT 0,
    accepted_records INTEGER DEFAULT 0,
    rejected_records INTEGER DEFAULT 0,
    inserted_records INTEGER DEFAULT 0,
    status VARCHAR(20) NOT NULL,
    imported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_ingestion_file_hash
        UNIQUE (source_type, file_hash),

    CONSTRAINT chk_ingestion_source_type
        CHECK (source_type IN ('aaa', 'billing'))
);