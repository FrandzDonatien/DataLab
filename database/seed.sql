
-- Clean previous demonstration data
TRUNCATE TABLE
    ra_intelligence.stg_aaa_usage,
    ra_intelligence.stg_billing_usage
RESTART IDENTITY;

-- AAA data
INSERT INTO ra_intelligence.stg_aaa_usage
    (service_id, usage_date, volume_mb, source_file)
VALUES
    ('228901001', '2026-11-25', 500, 'AAA_20261125.csv'),
    ('228901002', '2026-11-25', 800, 'AAA_20261125.csv'),
    ('228901003', '2026-11-25', 300, 'AAA_20261125.csv');

-- Billing data
INSERT INTO ra_intelligence.stg_billing_usage
    (service_id, usage_date, volume_mb, source_file)
VALUES
    ('228901001', '2026-11-25', 500, 'BILLING_20261125.csv'),
    ('228901002', '2026-11-25', 750, 'BILLING_20261125.csv'),
    ('228901004', '2026-11-25', 250, 'BILLING_20261125.csv');

-- Verify AAA
SELECT *
FROM ra_intelligence.stg_aaa_usage
ORDER BY service_id;

-- Verify Billing
SELECT *
FROM ra_intelligence.stg_billing_usage
ORDER BY service_id;