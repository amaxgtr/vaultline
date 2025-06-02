#!/bin/bash
# Vaultline Demo — FINISH script
# Run this from inside the vaultline directory
# after setup_vaultline.sh stopped partway through.
#
# Usage:
#   cd C:/path/to/vaultline
#   bash finish_vaultline.sh

set -e

echo ""
echo "==========================================="
echo "  Vaultline — Finishing git history"
echo "==========================================="
echo ""

# ── Verify we're in the right place ──────────────────────────────────────────
if [ ! -f "src/payments/processor.py" ]; then
  echo "ERROR: Run this from inside the vaultline directory."
  exit 1
fi

# Helper
commit() {
  local name="$1" email="$2" date="$3" msg="$4"
  GIT_AUTHOR_NAME="$name" GIT_AUTHOR_EMAIL="$email" \
  GIT_COMMITTER_NAME="$name" GIT_COMMITTER_EMAIL="$email" \
  GIT_AUTHOR_DATE="$date" GIT_COMMITTER_DATE="$date" \
  git commit -m "$msg"
}

# ── Step 1: Finish the hotfix branch and merge it ─────────────────────────────
echo "  Step 1: Completing hotfix/refund-race-condition..."

git checkout hotfix/refund-race-condition 2>/dev/null || git checkout -b hotfix/refund-race-condition

# Check if processor.py still has the FIXME comment or already has the lock
if grep -q "FIXME: race condition" src/payments/processor.py; then
  echo "  Patching processor.py (FIXME -> lock)..."
  python3 - << 'PYEOF'
content = open("src/payments/processor.py").read()
old = "            # FIXME: race condition here when two refunds submitted simultaneously\n            # Tracked in VAULT-1043 — needs distributed lock"
new = """            # VAULT-1043: Distributed lock prevents concurrent refund double-spend
            # Redis SETNX with 30s TTL as advisory lock per payment_id
            lock_key = f"refund_lock:{payment_id}"
            lock_acquired = self._acquire_lock(lock_key, ttl_seconds=30)
            if not lock_acquired:
                raise PaymentError(f"Refund already in progress for {payment_id}")"""
open("src/payments/processor.py", "w").write(content.replace(old, new))
print("  Patched FIXME -> lock")
PYEOF
else
  echo "  processor.py already patched, skipping."
fi

# Add lock stubs if not already there
if ! grep -q "_acquire_lock" src/payments/processor.py; then
  echo "  Adding lock stubs..."
  python3 - << 'PYEOF'
content = open("src/payments/processor.py").read()
old = "    def _blacklist_payment_method(self, mid): pass        # stub"
new = "    def _blacklist_payment_method(self, mid): pass        # stub\n    def _acquire_lock(self, key: str, ttl_seconds: int) -> bool: pass  # Redis SETNX\n    def _release_lock(self, key: str): pass                             # Redis DEL"
open("src/payments/processor.py", "w").write(content.replace(old, new))
print("  Lock stubs added")
PYEOF
fi

# Only commit if there's something staged/modified
if ! git diff --quiet src/payments/processor.py 2>/dev/null; then
  git add src/payments/processor.py
  commit "Alex Chen" "alex@vaultline.io" "2024-06-22T22:15:00" \
"hotfix(payments): distributed lock for concurrent refund race condition

VAULT-1043: Two simultaneous refund requests for the same payment_id
could both pass the amount validation check before either committed,
resulting in double-refunds exceeding the original charge amount.

Fix: Redis SETNX advisory lock with 30s TTL per payment_id.
Severity: HIGH — reported by 3 enterprise merchants in production."
  echo "  Committed hotfix."
else
  echo "  No changes to commit on hotfix branch — already committed."
fi

git checkout master
# Only merge if not already merged
if git merge-base --is-ancestor hotfix/refund-race-condition master 2>/dev/null; then
  echo "  hotfix/refund-race-condition already merged into master."
else
  git merge hotfix/refund-race-condition --no-ff \
    -m "Merge hotfix/refund-race-condition — VAULT-1043"
  echo "  Merged hotfix/refund-race-condition."
fi

# ── Step 2: Migrations ────────────────────────────────────────────────────────
echo "  Step 2: Adding migrations..."

if [ ! -d "migrations" ]; then
  mkdir -p migrations
fi

if [ ! -f "migrations/001_initial_schema.sql" ]; then
cat > migrations/001_initial_schema.sql << 'SQLEOF'
-- Vaultline Initial Schema | Migration 001 | Author: Alex Chen | 2024-06-01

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
    id           VARCHAR(32) PRIMARY KEY,
    payment_id   VARCHAR(32) REFERENCES payments(id),
    amount_cents INTEGER NOT NULL,
    reason       VARCHAR(100),
    gateway_ref  VARCHAR(255),
    status       VARCHAR(20) DEFAULT 'pending',
    created_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_payments_merchant ON payments(merchant_id);
CREATE INDEX idx_payments_status   ON payments(status);
CREATE INDEX idx_payments_created  ON payments(created_at DESC);
SQLEOF
fi

if [ ! -f "migrations/002_add_disputes.sql" ]; then
cat > migrations/002_add_disputes.sql << 'SQLEOF'
-- Vaultline Disputes | Migration 002 | Author: Priya Sharma | 2024-06-18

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
SQLEOF
fi

if [ ! -f "migrations/003_api_keys.sql" ]; then
cat > migrations/003_api_keys.sql << 'SQLEOF'
-- Vaultline API Keys | Migration 003 | Author: Alex Chen | 2024-06-15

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
SQLEOF
fi

git add migrations/
if ! git diff --cached --quiet; then
  commit "Marcus Webb" "marcus@vaultline.io" "2024-06-23T11:00:00" \
"feat(migrations): SQL schema for merchants, payments, disputes, API keys

001: Initial merchants, payments, refunds schema
002: Disputes and evidence tables (VAULT-1067)
003: API keys table + rate limit tier columns"
  echo "  Migrations committed."
else
  echo "  Migrations already committed."
fi

# ── Step 3: Processor pagination ─────────────────────────────────────────────
echo "  Step 3: Adding list_payments pagination..."

if ! grep -q "list_payments" src/payments/processor.py; then
python3 - << 'PYEOF'
content = open("src/payments/processor.py").read()
addition = """

    def list_payments(
        self,
        merchant_token: str,
        limit: int = 20,
        cursor: str = None,
        status: str = None,
    ) -> dict:
        \"\"\"
        Paginated payment list for a merchant.
        Uses cursor-based pagination (keyset) for performance at scale.
        Returns {\"data\": [...], \"has_more\": bool, \"next_cursor\": str|None}
        VAULT-1078: full implementation in next PR.
        \"\"\"
        if limit > 100:
            limit = 100
        return {"data": [], "has_more": False, "next_cursor": None}
"""
open("src/payments/processor.py", "w").write(content.rstrip() + addition)
print("  list_payments added")
PYEOF
  git add src/payments/processor.py
  commit "Priya Sharma" "priya@vaultline.io" "2024-06-25T14:00:00" \
"feat(payments): add list_payments with cursor pagination stub

VAULT-1078: Merchants need paginated payment history endpoint.
Keyset pagination for perf — offset wont scale past 50k records."
  echo "  Pagination committed."
else
  echo "  list_payments already present."
fi

# ── Step 4: Webhook async stubs ───────────────────────────────────────────────
echo "  Step 4: Adding webhook async queue stubs..."

if ! grep -q "enqueue_webhook" src/notifications/webhook.py; then
cat >> src/notifications/webhook.py << 'PYEOF'


# ── ASYNC QUEUE INTERFACE ─────────────────────────────────────────────────────
# VAULT-901: move webhook delivery to async worker queue

def enqueue_webhook(merchant_token: str, event_type: str, payload: dict, delay_seconds: int = 0) -> str:
    """
    Enqueue webhook for async delivery via Redis Queue / Celery.
    Returns job_id for tracking. NOT YET IMPLEMENTED.
    Synchronous dispatch_webhook() remains active until worker is live.
    """
    import uuid
    job_id = f"job_{uuid.uuid4().hex[:12]}"
    logger.info(f"[STUB] Would enqueue: event={event_type} job={job_id}")
    return job_id


def get_webhook_delivery_status(job_id: str) -> dict:
    """Check async delivery status. TODO: query Redis/DB."""
    return {"job_id": job_id, "status": "unknown", "attempts": 0}
PYEOF
  git add src/notifications/webhook.py
  commit "Alex Chen" "alex@vaultline.io" "2024-06-27T09:30:00" \
"feat(webhook): async queue interface stubs for VAULT-901

Adds enqueue_webhook() and get_webhook_delivery_status() stubs.
Synchronous dispatch_webhook() remains active until worker is live.
ETA for full async: Q3 2024"
  echo "  Webhook stubs committed."
else
  echo "  Webhook async stubs already present."
fi

# ── Step 5: Scripts ───────────────────────────────────────────────────────────
echo "  Step 5: Adding utility scripts..."

mkdir -p scripts

if [ ! -f "scripts/seed_demo_data.py" ]; then
cat > scripts/seed_demo_data.py << 'PYEOF'
#!/usr/bin/env python3
"""Seed demo data for Vaultline development. Usage: python scripts/seed_demo_data.py"""

import uuid, random

DEMO_MERCHANTS = [
    {"id": "m_acme001", "name": "Acme Corp",      "plan": "growth",     "email": "billing@acme.com"},
    {"id": "m_shop002", "name": "ShopLocal Inc",  "plan": "starter",    "email": "ops@shoplocal.io"},
    {"id": "m_saas003", "name": "CloudBase SaaS", "plan": "enterprise", "email": "payments@cloudbase.io"},
    {"id": "m_test004", "name": "Test Merchant",  "plan": "free",       "email": "dev@test.local"},
]

def generate_payment(merchant_id):
    return {
        "id":           f"pay_{uuid.uuid4().hex[:16]}",
        "merchant_id":  merchant_id,
        "amount_cents": random.choice([999, 1999, 4999, 9999, 19999, 49999]),
        "currency":     random.choice(["USD", "EUR", "GBP", "CAD"]),
        "status":       random.choice(["settled","settled","settled","failed","refunded"]),
        "gateway":      "stripe",
        "gateway_ref":  f"ch_{uuid.uuid4().hex[:24]}",
    }

def seed():
    print("Seeding demo data...")
    for m in DEMO_MERCHANTS:
        payments = [generate_payment(m["id"]) for _ in range(random.randint(5, 20))]
        settled  = [p for p in payments if p["status"] == "settled"]
        print(f"  {m['name']} ({m['plan']}): {len(payments)} payments, {len(settled)} settled")
    print("Done.")

if __name__ == "__main__":
    seed()
PYEOF
fi

if [ ! -f "scripts/check_api_health.py" ]; then
cat > scripts/check_api_health.py << 'PYEOF'
#!/usr/bin/env python3
"""Health check against local or staging Vaultline API. Usage: python scripts/check_api_health.py [base_url]"""

import sys, urllib.request, json

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"

def check(path):
    url = f"{BASE_URL}{path}"
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return {"url": url, "status": r.status, "body": json.loads(r.read())}
    except Exception as e:
        return {"url": url, "error": str(e)}

if __name__ == "__main__":
    result = check("/health")
    print(json.dumps(result, indent=2))
    sys.exit(0 if result.get("status") == 200 else 1)
PYEOF
fi

git add scripts/
if ! git diff --cached --quiet; then
  commit "Marcus Webb" "marcus@vaultline.io" "2024-06-28T16:00:00" \
"chore(scripts): seed demo data + health check helpers"
  echo "  Scripts committed."
else
  echo "  Scripts already committed."
fi

# ── Step 6: Merge feature/dispute-management ──────────────────────────────────
echo "  Step 6: Merging feature/dispute-management..."

if git merge-base --is-ancestor feature/dispute-management master 2>/dev/null; then
  echo "  feature/dispute-management already merged into master."
else
  git merge feature/dispute-management --no-ff \
    -m "Merge feature/dispute-management — VAULT-1067, VAULT-1069

Brings in DisputeManager and Ledger from feature branch.
Ready for integration testing — not yet wired into main API routes.

Co-authored-by: Priya Sharma <priya@vaultline.io>
Co-authored-by: Marcus Webb <marcus@vaultline.io>"
  echo "  feature/dispute-management merged."
fi

# ── Done ──────────────────────────────────────────────────────────────────────
echo ""
echo "==========================================="
echo "  Done! Final git history:"
echo "==========================================="
git log --oneline --graph --all
echo ""
echo "Authors:"
git log --format="%an" | sort | uniq -c | sort -rn
