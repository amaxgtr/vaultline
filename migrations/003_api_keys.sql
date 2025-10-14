-- Vaultline API Keys | Migration: 003 | Author: Alex Chen | Date: 2024-06-15

CREATE TABLE api_keys (
    id          SERIAL PRIMARY KEY,
    merchant_id VARCHAR(32) REFERENCES merchants(id),
    key_hash    VARCHAR(64) UNIQUE NOT NULL,
    prefix      VARCHAR(20) NOT NULL,
    test_mode   BOOLEAN DEFAULT FALSE,
    last_used   TIMESTAMPTZ,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    revoked_at  TIMESTAMPTZ
);

CREATE INDEX idx_api_keys_merchant ON api_keys(merchant_id);
CREATE INDEX idx_api_keys_hash     ON api_keys(key_hash);

-- Scale: feat(reporting): real-time analytics pipeline
-- Applied: 2026-03-28

-- Scale: fix(recurring): timezone handling for billing cycle cutover
-- Applied: 2026-03-28

-- Scale: chore: seed demo data for staging environment
-- Applied: 2026-03-28

-- Scale: test(disputes): dispute lifecycle integration tests
-- Applied: 2026-03-28

-- Scale: fix(recurring): proration calculation off by one day — VAULT-1043 — VAULT-1098
-- Applied: 2026-03-28

-- Scale: perf(reporting): query optimisation for large transaction sets
-- Applied: 2026-03-28

-- Scale: docs: API reference documentation update
-- Applied: 2026-03-28

-- Scale: feat(recurring): dunning management for failed payments
-- Applied: 2026-03-28

-- Scale: feat(recurring): dunning management for failed payments
-- Applied: 2026-03-28

-- Scale: chore: seed demo data for staging environment — VAULT-1116
-- Applied: 2026-03-28

-- Scale: fix(merchants): portal session timeout not refreshing correctly — VAULT-1121
-- Applied: 2026-03-28

-- Scale: fix(recurring): proration calculation off by one day — VAULT-1043
-- Applied: 2026-03-28

-- Scale: feat(ledger): account reconciliation and balance verification — VAULT-1127
-- Applied: 2026-03-28
