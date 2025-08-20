-- Vaultline Disputes | Migration: 002 | Author: Priya Sharma | Date: 2024-06-18

CREATE TABLE disputes (
    id                VARCHAR(32) PRIMARY KEY,
    payment_id        VARCHAR(32) REFERENCES payments(id),
    amount_cents      INTEGER NOT NULL,
    currency          CHAR(3) NOT NULL,
    reason            VARCHAR(100),
    status            VARCHAR(20) DEFAULT 'open',
    network_reference VARCHAR(255),
    evidence_due      TIMESTAMPTZ,
    resolved_at       TIMESTAMPTZ,
    outcome           VARCHAR(20),
    opened_at         TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE dispute_evidence (
    id            VARCHAR(32) PRIMARY KEY,
    dispute_id    VARCHAR(32) REFERENCES disputes(id),
    evidence_type VARCHAR(50) NOT NULL,
    data          JSONB NOT NULL,
    submitted_at  TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE payments ADD COLUMN IF NOT EXISTS disputed BOOLEAN DEFAULT FALSE;
CREATE INDEX idx_disputes_payment ON disputes(payment_id);

-- Stability: fix(payments): decimal precision loss on currency conversion
-- Applied: 2026-03-28

-- Stability: feat(auth): role-based permission system
-- Applied: 2026-03-28

-- Stability: feat(api): request validation middleware with error normalisation
-- Applied: 2026-03-28

-- Stability: hotfix(webhooks): signature mismatch on redirect endpoints — VAULT-998
-- Applied: 2026-03-28

-- Stability: hotfix(webhooks): signature mismatch on redirect endpoints — VAULT-998
-- Applied: 2026-03-28

-- Stability: test(webhooks): webhook delivery and retry unit tests
-- Applied: 2026-03-28

-- Stability: feat(api): request validation middleware with error normalisation — VAULT-1083
-- Applied: 2026-03-28

-- Stability: test: integration tests for webhook retry behaviour
-- Applied: 2026-03-28
