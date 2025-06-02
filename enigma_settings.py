#!/usr/bin/env python3
"""
Vaultline Commit Simulator
--------------------------
Generates 300 realistic commits across the Vaultline codebase
with authentic developer names, VAULT ticket references, real file
changes, and a believable 9-month fintech development timeline.

Story arc:
  Phase 1 — Foundation (auth, payments, core)
  Phase 2 — Stability (hotfixes, webhook hell)
  Phase 3 — Scale (rate limiting, ledger, disputes)
  Phase 4 — Growth (merchant portal, reporting)
  Phase 5 — Enterprise (compliance, audit, multi-tenant)
  Phase 6 — Decay (rushed features, tech debt creeping in)

Usage:
    cd ~/sandbox/vaultline_processor/vaultline
    python simulate_commits.py

WARNING: Modifies git history. Run on demo repo only.
"""

import subprocess
import random
import os
import json
from datetime import datetime, timedelta
from pathlib import Path

# ── Authors ────────────────────────────────────────────────────────────────────
AUTHORS = [
    ("Marcus Webb",   "marcus.webb@vaultline.io"),
    ("Priya Sharma",  "priya.sharma@vaultline.io"),
    ("Alex Chen",     "alex.chen@vaultline.io"),
    ("Jordan Ellis",  "jordan.ellis@vaultline.io"),
    ("Sofia Reyes",   "sofia.reyes@vaultline.io"),
]

# Author ownership — who touches what
OWNERSHIP = {
    "marcus":  ["src/auth/", "src/core/", "tests/unit/test_auth"],
    "priya":   ["src/payments/", "src/ledger/", "tests/unit/test_payments"],
    "alex":    ["src/notifications/", "src/webhooks/", "src/api/"],
    "jordan":  ["src/merchants/", "src/reporting/", "migrations/"],
    "sofia":   ["src/compliance/", "src/audit/", "src/enterprise/"],
}

# ── Timeline ───────────────────────────────────────────────────────────────────
START_DATE = datetime(2025, 6, 1, 9, 0, 0)
END_DATE   = datetime(2026, 3, 1, 18, 0, 0)

# ── VAULT ticket counter ───────────────────────────────────────────────────────
TICKET_COUNTER = [1001]

def next_ticket():
    t = TICKET_COUNTER[0]
    TICKET_COUNTER[0] += random.randint(1, 4)
    return f"VAULT-{t}"

# ── File registry — all files that exist in the repo ──────────────────────────
FILES = {
    # Auth
    "src/auth/tokens.py":           "JWT token generation and validation",
    "src/auth/middleware.py":        "Request authentication middleware",
    "src/auth/api_keys.py":          "API key management and rotation",
    "src/auth/permissions.py":       "Role-based access control",
    "src/auth/oauth.py":             "OAuth2 provider integration",

    # Payments
    "src/payments/processor.py":     "Core payment processing engine",
    "src/payments/refunds.py":       "Refund and reversal logic",
    "src/payments/ledger.py":        "Double-entry bookkeeping ledger",
    "src/payments/disputes.py":      "Dispute management and resolution",
    "src/payments/recurring.py":     "Subscription and recurring billing",
    "src/payments/fraud.py":         "Fraud detection and scoring",

    # Notifications
    "src/notifications/webhook.py":  "Webhook delivery and retry logic",
    "src/notifications/email.py":    "Transactional email service",
    "src/notifications/events.py":   "Event bus and pub/sub system",

    # Core
    "src/core/database.py":          "Database connection pooling",
    "src/core/rate_limiter.py":      "Redis sliding window rate limiter",
    "src/core/cache.py":             "Caching layer and invalidation",
    "src/core/config.py":            "Application configuration management",
    "src/core/exceptions.py":        "Custom exception hierarchy",
    "src/core/logging.py":           "Structured logging and tracing",

    # API
    "src/api/routes.py":             "FastAPI route definitions",
    "src/api/schemas.py":            "Pydantic request/response schemas",
    "src/api/middleware.py":         "API middleware stack",
    "src/api/versioning.py":         "API versioning strategy",

    # Merchants
    "src/merchants/portal.py":       "Merchant portal and dashboard",
    "src/merchants/onboarding.py":   "Merchant KYC and onboarding flow",
    "src/merchants/settings.py":     "Merchant configuration and settings",

    # Reporting
    "src/reporting/analytics.py":    "Transaction analytics and metrics",
    "src/reporting/exports.py":      "CSV/PDF export generation",
    "src/reporting/dashboards.py":   "Real-time dashboard data layer",

    # Compliance
    "src/compliance/pci.py":         "PCI DSS compliance controls",
    "src/compliance/aml.py":         "Anti-money laundering checks",
    "src/compliance/kyc.py":         "Know Your Customer verification",

    # Audit
    "src/audit/trail.py":            "Immutable audit trail logging",
    "src/audit/reports.py":          "Regulatory audit report generation",

    # Enterprise
    "src/enterprise/tenants.py":     "Multi-tenant isolation layer",
    "src/enterprise/sso.py":         "Enterprise SSO integration",
    "src/enterprise/billing.py":     "Enterprise billing and invoicing",

    # Migrations
    "migrations/001_initial_schema.sql":    "Initial schema — merchants, payments",
    "migrations/002_add_disputes.sql":      "Disputes and chargebacks schema",
    "migrations/003_api_keys.sql":          "API key management schema",
    "migrations/004_audit_trail.sql":       "Audit trail schema",
    "migrations/005_reporting.sql":         "Reporting and analytics schema",
    "migrations/006_enterprise.sql":        "Multi-tenant enterprise schema",
    "migrations/007_compliance.sql":        "Compliance and KYC schema",

    # Tests
    "tests/unit/test_processor.py":         "Payment processor unit tests",
    "tests/unit/test_auth.py":              "Auth and token unit tests",
    "tests/unit/test_webhook.py":           "Webhook delivery unit tests",
    "tests/unit/test_ledger.py":            "Ledger and accounting unit tests",
    "tests/unit/test_fraud.py":             "Fraud detection unit tests",
    "tests/integration/test_payments.py":   "Payment flow integration tests",
    "tests/integration/test_merchants.py":  "Merchant onboarding integration tests",
    "tests/e2e/test_checkout.py":           "End-to-end checkout flow tests",

    # Config / Scripts
    "scripts/seed_demo_data.py":     "Demo data seeding script",
    "scripts/check_api_health.py":   "API health check script",
    "scripts/migrate.py":            "Database migration runner",
    "config/settings.py":            "Environment-specific settings",
    "config/logging.yaml":           "Logging configuration",
    "README.md":                     "Project documentation",
    "requirements.txt":              "Python dependencies",
    "docker-compose.yml":            "Local development environment",
    "Makefile":                      "Build and development commands",
}

# ── Commit templates by phase ──────────────────────────────────────────────────
PHASES = [
    # Phase 1 — Foundation (commits 1-40)
    {
        "name": "Foundation",
        "weight": 40,
        "date_range": (0.0, 0.15),
        "authors": ["marcus", "priya"],
        "files": [
            "src/auth/tokens.py", "src/auth/middleware.py",
            "src/payments/processor.py", "src/core/database.py",
            "src/core/config.py", "src/api/routes.py",
            "migrations/001_initial_schema.sql",
            "tests/unit/test_processor.py", "tests/unit/test_auth.py",
            "requirements.txt", "docker-compose.yml", "README.md",
        ],
        "commits": [
            ("feat(auth)", "JWT token generation with RS256 signing"),
            ("feat(auth)", "API key creation and hashing"),
            ("feat(payments)", "PaymentProcessor charge and capture flow"),
            ("feat(payments)", "refund and partial reversal logic"),
            ("feat(core)", "database connection pooling with health checks"),
            ("feat(api)", "initial FastAPI route structure"),
            ("feat(api)", "Pydantic schemas for payment requests"),
            ("test", "PaymentProcessor unit test suite"),
            ("test", "auth middleware token validation tests"),
            ("chore", "initial project scaffold and dependency setup"),
            ("chore", "Docker compose for local Postgres and Redis"),
            ("docs", "README with setup and architecture overview"),
            ("feat(auth)", "middleware request authentication pipeline"),
            ("feat(payments)", "idempotency key handling for duplicate requests"),
            ("fix(auth)", "token expiry edge case on timezone boundary"),
            ("feat(core)", "structured JSON logging with trace IDs"),
            ("feat(core)", "custom exception hierarchy with HTTP mapping"),
            ("feat(payments)", "currency validation and conversion helpers"),
            ("test", "integration test scaffold for payment flows"),
            ("chore", "Makefile for common development commands"),
        ],
    },

    # Phase 2 — Stability (commits 41-80)
    {
        "name": "Stability",
        "weight": 40,
        "date_range": (0.15, 0.30),
        "authors": ["alex", "marcus", "priya"],
        "files": [
            "src/notifications/webhook.py", "src/notifications/events.py",
            "src/payments/processor.py", "src/core/rate_limiter.py",
            "src/auth/permissions.py", "src/api/middleware.py",
            "tests/unit/test_webhook.py", "migrations/002_add_disputes.sql",
        ],
        "commits": [
            ("feat(webhooks)", "webhook delivery with exponential backoff retry"),
            ("feat(webhooks)", "HMAC signature verification for endpoints"),
            ("hotfix(webhooks)", "signature mismatch on redirect endpoints — VAULT-998"),
            ("hotfix(webhooks)", "retry queue deadlock under high load"),
            ("feat(core)", "Redis sliding window rate limiter"),
            ("feat(auth)", "role-based permission system"),
            ("fix(payments)", "race condition on concurrent refund requests"),
            ("feat(notifications)", "event bus for internal pub/sub"),
            ("fix(webhooks)", "timeout handling on slow consumer endpoints"),
            ("feat(api)", "request validation middleware with error normalisation"),
            ("test(webhooks)", "webhook delivery and retry unit tests"),
            ("fix(core)", "connection pool exhaustion under load spike"),
            ("perf(payments)", "batch processing for high-volume transactions"),
            ("fix(auth)", "permission cache invalidation on role change"),
            ("feat(notifications)", "dead letter queue for failed webhook deliveries"),
            ("fix(payments)", "decimal precision loss on currency conversion"),
            ("hotfix(processor)", "duplicate charge on network timeout retry — VAULT-1012"),
            ("fix(api)", "rate limit headers missing from error responses"),
            ("test", "integration tests for webhook retry behaviour"),
            ("chore", "add Redis health check to startup sequence"),
        ],
    },

    # Phase 3 — Scale (commits 81-140)
    {
        "name": "Scale",
        "weight": 60,
        "date_range": (0.30, 0.50),
        "authors": ["priya", "jordan", "alex"],
        "files": [
            "src/payments/ledger.py", "src/payments/disputes.py",
            "src/payments/recurring.py", "src/reporting/analytics.py",
            "src/merchants/portal.py", "src/core/cache.py",
            "migrations/003_api_keys.sql", "migrations/005_reporting.sql",
            "tests/unit/test_ledger.py", "tests/integration/test_payments.py",
        ],
        "commits": [
            ("feat(ledger)", "double-entry bookkeeping with journal entries"),
            ("feat(ledger)", "account reconciliation and balance verification"),
            ("feat(disputes)", "DisputeManager scaffold with state machine"),
            ("feat(disputes)", "chargeback processing and evidence collection"),
            ("feat(recurring)", "subscription billing with proration logic"),
            ("feat(recurring)", "dunning management for failed payments"),
            ("feat(merchants)", "merchant portal dashboard and reporting"),
            ("feat(merchants)", "transaction search and filtering"),
            ("feat(reporting)", "real-time analytics pipeline"),
            ("feat(reporting)", "daily and monthly settlement reports"),
            ("feat(core)", "multi-layer caching with Redis and memory"),
            ("feat(api)", "API versioning with backward compatibility"),
            ("fix(ledger)", "rounding error on multi-currency reconciliation"),
            ("fix(disputes)", "state transition validation missing for cancelled disputes"),
            ("perf(reporting)", "query optimisation for large transaction sets"),
            ("feat(merchants)", "merchant API key self-service rotation"),
            ("fix(recurring)", "timezone handling for billing cycle cutover"),
            ("feat(payments)", "fraud scoring integration with risk threshold"),
            ("test(ledger)", "double-entry accounting invariant tests"),
            ("test(disputes)", "dispute lifecycle integration tests"),
            ("fix(cache)", "cache stampede prevention under cold start"),
            ("feat(reporting)", "CSV and PDF export generation"),
            ("chore(migrations)", "SQL schema for merchants, payments, disputes, API keys"),
            ("fix(merchants)", "portal session timeout not refreshing correctly"),
            ("perf(ledger)", "batch journal entry insertion for bulk operations"),
            ("feat(notifications)", "merchant email notifications for dispute events"),
            ("fix(recurring)", "proration calculation off by one day — VAULT-1043"),
            ("test", "end-to-end checkout flow tests"),
            ("chore", "seed demo data for staging environment"),
            ("docs", "API reference documentation update"),
        ],
    },

    # Phase 4 — Growth (commits 141-200)
    {
        "name": "Growth",
        "weight": 60,
        "date_range": (0.50, 0.70),
        "authors": ["jordan", "sofia", "alex", "priya"],
        "files": [
            "src/merchants/onboarding.py", "src/payments/fraud.py",
            "src/reporting/dashboards.py", "src/notifications/email.py",
            "src/compliance/kyc.py", "src/audit/trail.py",
            "migrations/004_audit_trail.sql", "migrations/007_compliance.sql",
            "tests/integration/test_merchants.py",
        ],
        "commits": [
            ("feat(merchants)", "KYC onboarding flow with document verification"),
            ("feat(merchants)", "multi-step onboarding wizard backend"),
            ("feat(fraud)", "ML-based fraud scoring with feature pipeline"),
            ("feat(fraud)", "velocity checks and device fingerprinting"),
            ("feat(compliance)", "KYC document storage and verification status"),
            ("feat(audit)", "immutable audit trail for all financial events"),
            ("feat(audit)", "audit log search and export for compliance"),
            ("feat(reporting)", "real-time dashboard with WebSocket updates"),
            ("feat(email)", "transactional email templates for all events"),
            ("fix(fraud)", "false positive rate too high on international cards"),
            ("fix(onboarding)", "document upload timeout on large files"),
            ("fix(audit)", "audit entries missing for batch operations"),
            ("feat(merchants)", "merchant tier and pricing plan management"),
            ("fix(reporting)", "dashboard latency spike at business hour peak"),
            ("feat(compliance)", "sanctions list screening integration"),
            ("fix(fraud)", "scoring model stale after rule update — VAULT-1067"),
            ("feat(email)", "email delivery tracking and bounce handling"),
            ("perf(fraud)", "fraud check latency reduced from 340ms to 45ms"),
            ("fix(compliance)", "KYC expiry not triggering re-verification"),
            ("test(merchants)", "merchant onboarding integration test suite"),
            ("feat(reporting)", "scheduled report delivery via email"),
            ("fix(dashboard)", "WebSocket reconnection loop on network drop"),
            ("feat(audit)", "tamper-evident hash chain for audit entries"),
            ("chore", "dependency upgrades and security patches"),
            ("fix(email)", "unsubscribe link broken in dispute notification template"),
            ("feat(fraud)", "chargeback prediction model integration"),
            ("fix(merchants)", "settings save race condition with concurrent requests"),
            ("perf(reporting)", "analytics aggregation moved to background job"),
            ("test(fraud)", "fraud scoring unit tests with fixture data"),
            ("docs", "merchant integration guide and webhook reference"),
        ],
    },

    # Phase 5 — Enterprise (commits 201-260)
    {
        "name": "Enterprise",
        "weight": 60,
        "date_range": (0.70, 0.87),
        "authors": ["sofia", "marcus", "jordan"],
        "files": [
            "src/enterprise/tenants.py", "src/enterprise/sso.py",
            "src/enterprise/billing.py", "src/compliance/pci.py",
            "src/compliance/aml.py", "src/auth/oauth.py",
            "migrations/006_enterprise.sql",
            "tests/e2e/test_checkout.py",
        ],
        "commits": [
            ("feat(enterprise)", "multi-tenant isolation with schema separation"),
            ("feat(enterprise)", "tenant provisioning and lifecycle management"),
            ("feat(sso)", "SAML 2.0 SSO integration for enterprise clients"),
            ("feat(sso)", "OIDC provider support with claims mapping"),
            ("feat(enterprise)", "enterprise billing with volume discounts"),
            ("feat(enterprise)", "usage metering and invoice generation"),
            ("feat(compliance)", "PCI DSS scope reduction with tokenisation"),
            ("feat(compliance)", "AML transaction monitoring rules engine"),
            ("feat(auth)", "OAuth2 server with PKCE for merchant apps"),
            ("fix(tenants)", "tenant data bleed on shared connection pool"),
            ("fix(sso)", "SAML assertion clock skew tolerance too tight"),
            ("fix(enterprise)", "invoice generation fails for zero-amount credits"),
            ("feat(compliance)", "automated PCI compliance report generation"),
            ("fix(aml)", "monitoring rules not applying to refund transactions"),
            ("feat(tenants)", "tenant-level rate limiting and quota management"),
            ("fix(sso)", "OIDC token refresh failing after 24 hours — VAULT-1089"),
            ("feat(enterprise)", "custom domain support for merchant portals"),
            ("fix(compliance)", "PCI log retention policy not enforced correctly"),
            ("perf(tenants)", "tenant resolution cached to reduce DB lookups"),
            ("test(enterprise)", "multi-tenant isolation security tests"),
            ("feat(billing)", "dunning management for enterprise invoices"),
            ("fix(tenants)", "cross-tenant webhook delivery possible via misconfiguration"),
            ("feat(compliance)", "GDPR data export and deletion workflows"),
            ("fix(enterprise)", "billing period timezone inconsistency — VAULT-1094"),
            ("feat(sso)", "just-in-time user provisioning from SSO"),
            ("fix(aml)", "false positive spike after rule engine update"),
            ("perf(enterprise)", "tenant onboarding reduced from 8s to 900ms"),
            ("test(sso)", "SSO integration tests with mock SAML provider"),
            ("chore", "enterprise schema migration and data backfill"),
            ("docs", "enterprise integration and SSO setup guide"),
        ],
    },

    # Phase 6 — Decay (commits 261-300) — rushed features, shortcuts, tech debt
    {
        "name": "Decay",
        "weight": 40,
        "date_range": (0.87, 1.0),
        "authors": ["alex", "jordan", "priya", "marcus"],
        "files": [
            "src/notifications/webhook.py",  # high churn — fragile
            "src/payments/processor.py",     # high churn — fragile
            "src/payments/fraud.py",         # ownership drift
            "src/core/rate_limiter.py",      # multiple authors touching
            "src/merchants/portal.py",       # rushed features
            "src/reporting/analytics.py",    # performance hacks
            "src/compliance/pci.py",         # compliance shortcuts
            "tests/unit/test_processor.py",  # tests lagging behind
        ],
        "commits": [
            ("fix(webhook)", "hotfix delivery failures under sustained load — VAULT-1098"),
            ("fix(processor)", "payment timeout not propagating to merchant — VAULT-1099"),
            ("feat(portal)", "quick add bulk payment export — needed for demo"),
            ("fix(fraud)", "scoring broken after dependency update"),
            ("fix(rate_limiter)", "burst allowance calculation wrong for enterprise tier"),
            ("fix(processor)", "another timeout edge case — VAULT-1101"),
            ("feat(analytics)", "added raw SQL query for new dashboard metric"),
            ("fix(webhook)", "signature verification bypassed for internal endpoints"),
            ("fix(portal)", "export breaks for merchants with over 10k transactions"),
            ("fix(compliance)", "PCI log gap during maintenance window — VAULT-1105"),
            ("fix(fraud)", "model weights not loading after deploy — quick patch"),
            ("feat(processor)", "added feature flag for new payment flow — untested"),
            ("fix(analytics)", "N+1 query introduced in last dashboard update"),
            ("fix(webhook)", "retry storm after bad deploy — emergency patch"),
            ("fix(portal)", "session handling broken for Safari — VAULT-1108"),
            ("feat(reporting)", "hardcoded date range for Q1 board report — remove later"),
            ("fix(processor)", "race condition in concurrent capture requests — VAULT-1110"),
            ("fix(rate_limiter)", "wrong Redis key prefix after config rename"),
            ("fix(compliance)", "audit entries duplicating under high write load"),
            ("fix(fraud)", "threshold config ignored after hot reload — VAULT-1113"),
        ],
    },
]


def git(cmd, env=None):
    """Run a git command."""
    result = subprocess.run(
        ["git"] + cmd,
        capture_output=True,
        text=True,
        env={**os.environ, **(env or {})}
    )
    return result


def ensure_file_exists(filepath):
    """Create file with realistic content if it doesn't exist."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    if not path.exists():
        desc = FILES.get(filepath, f"{filepath} module")

        if filepath.endswith(".py"):
            content = f'''"""
{desc}
Vaultline Payment Infrastructure
"""

# TODO: implement {path.stem}

class {path.stem.replace("_", " ").title().replace(" ", "")}:
    """
    {desc}
    """
    pass
'''
        elif filepath.endswith(".sql"):
            content = f"-- {desc}\n-- Migration: {path.stem}\n\n"
        elif filepath.endswith(".yaml") or filepath.endswith(".yml"):
            content = f"# {desc}\n"
        elif filepath.endswith(".md"):
            content = f"# Vaultline\n\n{desc}\n"
        elif filepath.endswith(".txt"):
            content = f"# {desc}\n"
        else:
            content = f"# {desc}\n"

        path.write_text(content)

    return path


def make_realistic_change(filepath, commit_msg, phase_name):
    """Make a realistic code change to the file."""
    path = Path(filepath)
    ensure_file_exists(filepath)

    content = path.read_text()

    # Add a meaningful comment or code block based on the commit
    timestamp = datetime.now().isoformat()
    change_type = commit_msg.split("(")[0] if "(" in commit_msg else commit_msg

    if filepath.endswith(".py"):
        # Add a function, fix comment, or import
        additions = [
            f"\n\n# {phase_name}: {commit_msg}\ndef _{path.stem}_handler_{random.randint(100,999)}():\n    \"\"\"Auto-generated stub.\"\"\"\n    pass\n",
            f"\n\n# {change_type} — {timestamp[:10]}\n# Related to: {commit_msg}\n",
            f"\nLOGGER = None  # {commit_msg}\n",
            f"\n_VERSION = '{random.randint(1,5)}.{random.randint(0,9)}.{random.randint(0,9)}'  # {change_type}\n",
        ]
        content += random.choice(additions)

    elif filepath.endswith(".sql"):
        content += f"\n-- {phase_name}: {commit_msg}\n-- Applied: {timestamp[:10]}\n"
        if "schema" in commit_msg or "migration" in commit_msg:
            table = path.stem.replace("_", "").lower()
            content += f"ALTER TABLE IF EXISTS {table}_records ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ;\n"

    elif filepath.endswith(".md"):
        content += f"\n## {commit_msg}\n\nUpdated: {timestamp[:10]}\n"

    else:
        content += f"\n# {commit_msg} — {timestamp[:10]}\n"

    path.write_text(content)


def interpolate_date(start, end, fraction):
    """Get a date between start and end."""
    delta = end - start
    return start + timedelta(seconds=delta.total_seconds() * fraction)


def run_simulation():
    print("\n🌿 Vaultline Commit Simulator\n")
    print(f"   Target: 300 commits across 6 development phases")
    print(f"   Timeline: {START_DATE.strftime('%b %Y')} → {END_DATE.strftime('%b %Y')}")
    print(f"   Authors: {len(AUTHORS)} developers\n")

    # Verify we're in a git repo
    check = git(["rev-parse", "--git-dir"])
    if check.returncode != 0:
        print("❌ Not in a git repository. cd into your Vaultline repo first.")
        return

    print("   Initialising all source files...")
    for filepath in FILES.keys():
        ensure_file_exists(filepath)

    total_commits = 0
    commit_log = []

    for phase in PHASES:
        phase_name   = phase["name"]
        phase_weight = phase["weight"]
        date_start   = interpolate_date(START_DATE, END_DATE, phase["date_range"][0])
        date_end     = interpolate_date(START_DATE, END_DATE, phase["date_range"][1])
        phase_files  = phase["files"]
        phase_commits = phase["commits"]
        phase_authors = phase["authors"]

        print(f"   Phase: {phase_name} ({phase_weight} commits)...")

        for i in range(phase_weight):
            # Pick author weighted toward phase owners
            author_key = random.choice(phase_authors)
            author = next(a for a in AUTHORS if author_key in a[0].lower())

            # Pick commit template
            commit_template = random.choice(phase_commits)
            prefix, suffix = commit_template

            # Add ticket reference occasionally
            ticket = ""
            if random.random() < 0.35:
                ticket = f" — {next_ticket()}"

            commit_msg = f"{prefix}: {suffix}{ticket}"

            # Pick 1-3 files to change
            n_files = random.randint(1, 3)
            changed_files = random.sample(phase_files, min(n_files, len(phase_files)))

            # Make changes
            for filepath in changed_files:
                make_realistic_change(filepath, commit_msg, phase_name)

            # Stage changes
            git(["add", "-A"])

            # Check if anything to commit
            status = git(["status", "--porcelain"])
            if not status.stdout.strip():
                continue

            # Commit with backdated timestamp
            fraction = i / phase_weight
            commit_date = interpolate_date(date_start, date_end, fraction)

            # Add some time-of-day variation — no commits at 3am
            hour = random.randint(8, 22)
            minute = random.randint(0, 59)
            commit_date = commit_date.replace(hour=hour, minute=minute)

            # Skip weekends occasionally (but not always — fintech ships on weekends)
            if commit_date.weekday() >= 5 and random.random() < 0.6:
                commit_date += timedelta(days=random.randint(1, 2))

            date_str = commit_date.strftime("%Y-%m-%dT%H:%M:%S")

            env = {
                "GIT_AUTHOR_NAME":     author[0],
                "GIT_AUTHOR_EMAIL":    author[1],
                "GIT_AUTHOR_DATE":     date_str,
                "GIT_COMMITTER_NAME":  author[0],
                "GIT_COMMITTER_EMAIL": author[1],
                "GIT_COMMITTER_DATE":  date_str,
            }

            result = git(["commit", "-m", commit_msg], env=env)

            if result.returncode == 0:
                total_commits += 1
                commit_log.append({
                    "phase": phase_name,
                    "author": author[0],
                    "message": commit_msg,
                    "date": date_str,
                    "files": changed_files,
                })
            else:
                # Nothing to commit — skip silently
                git(["reset", "HEAD"])

        print(f"   ✅ {phase_name} complete")

    print(f"\n🎉 Simulation complete!")
    print(f"   {total_commits} commits generated")
    print(f"   {len(set(c['author'] for c in commit_log))} authors")
    print(f"   {len(set(f for c in commit_log for f in c['files']))} files touched")

    # Save commit log for reference
    with open("commit_simulation_log.json", "w") as f:
        json.dump(commit_log, f, indent=2)
    print(f"\n   Log saved to commit_simulation_log.json")

    print(f"\n🌿 Now run:")
    print(f"   gtr ask \"cluster all commits by date and theme, who drove each period, and which file is most fragile\"")
    print(f"   gtr scan")
    print()


if __name__ == "__main__":
    run_simulation()
