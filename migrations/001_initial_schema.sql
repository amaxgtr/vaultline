-- Vaultline Initial Schema
-- Migration: 001 | Author: Alex Chen | Date: 2024-06-01

CREATE TABLE merchants (
    id              VARCHAR(32) PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    email           VARCHAR(255) UNIQUE NOT NULL,
    plan            VARCHAR(20) DEFAULT 'starter',
    webhook_url     TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE payments (
    id              VARCHAR(32) PRIMARY KEY,
    merchant_id     VARCHAR(32) REFERENCES merchants(id),
    amount_cents    INTEGER NOT NULL CHECK (amount_cents > 0),
    currency        CHAR(3) NOT NULL,
    status          VARCHAR(20) NOT NULL DEFAULT 'pending',
    gateway         VARCHAR(20) NOT NULL,
    gateway_ref     VARCHAR(255),
    fee_cents       INTEGER,
    metadata        JSONB DEFAULT '{}',
    idempotency_key VARCHAR(255) UNIQUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE refunds (
    id          VARCHAR(32) PRIMARY KEY,
    payment_id  VARCHAR(32) REFERENCES payments(id),
    amount_cents INTEGER NOT NULL,
    reason      VARCHAR(100),
    gateway_ref VARCHAR(255),
    status      VARCHAR(20) DEFAULT 'pending',
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_payments_merchant ON payments(merchant_id);
CREATE INDEX idx_payments_status   ON payments(status);
CREATE INDEX idx_payments_created  ON payments(created_at DESC);

-- Foundation: feat(payments): idempotency key handling for duplicate requests
-- Applied: 2026-03-28

-- Foundation: feat(payments): currency validation and conversion helpers
-- Applied: 2026-03-28

-- Foundation: feat(api): Pydantic schemas for payment requests
-- Applied: 2026-03-28
ALTER TABLE IF EXISTS 001initialschema_records ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;

-- Foundation: feat(core): database connection pooling with health checks — VAULT-1021
-- Applied: 2026-03-28

-- Foundation: chore: Docker compose for local Postgres and Redis — VAULT-1034
-- Applied: 2026-03-28
