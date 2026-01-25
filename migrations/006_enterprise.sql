-- Multi-tenant enterprise schema
-- Migration: 006_enterprise


-- Enterprise: fix(sso): OIDC token refresh failing after 24 hours — VAULT-1089
-- Applied: 2026-03-28

-- Enterprise: fix(enterprise): invoice generation fails for zero-amount credits — VAULT-1185
-- Applied: 2026-03-28

-- Enterprise: fix(aml): false positive spike after rule engine update
-- Applied: 2026-03-28

-- Enterprise: feat(compliance): PCI DSS scope reduction with tokenisation
-- Applied: 2026-03-28

-- Enterprise: feat(billing): dunning management for enterprise invoices
-- Applied: 2026-03-28

-- Enterprise: fix(sso): SAML assertion clock skew tolerance too tight
-- Applied: 2026-03-28

-- Enterprise: fix(aml): false positive spike after rule engine update
-- Applied: 2026-03-28

-- Enterprise: feat(sso): SAML 2.0 SSO integration for enterprise clients
-- Applied: 2026-03-28

-- Enterprise: feat(compliance): AML transaction monitoring rules engine — VAULT-1209
-- Applied: 2026-03-28

-- Enterprise: fix(tenants): tenant data bleed on shared connection pool — VAULT-1212
-- Applied: 2026-03-28

-- Enterprise: fix(enterprise): invoice generation fails for zero-amount credits
-- Applied: 2026-03-28

-- Enterprise: chore: enterprise schema migration and data backfill
-- Applied: 2026-03-28
ALTER TABLE IF EXISTS 006enterprise_records ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;

-- Enterprise: feat(compliance): AML transaction monitoring rules engine — VAULT-1217
-- Applied: 2026-03-28

-- Enterprise: test(sso): SSO integration tests with mock SAML provider
-- Applied: 2026-03-28

-- Enterprise: perf(enterprise): tenant onboarding reduced from 8s to 900ms — VAULT-1223
-- Applied: 2026-03-28
