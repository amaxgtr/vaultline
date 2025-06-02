#!/bin/bash
# Vaultline Demo Repo — Git History Setup
# Run from INSIDE the vaultline directory after unzipping:
#   cd vaultline
#   bash setup_vaultline.sh

set -e
echo ""
echo "==========================================="
echo "  Vaultline Demo — Building git history"
echo "==========================================="
echo ""

# Helper: commit with specific author + date
commit() {
  local name="$1" email="$2" date="$3" msg="$4"
  GIT_AUTHOR_NAME="$name" GIT_AUTHOR_EMAIL="$email" \
  GIT_COMMITTER_NAME="$name" GIT_COMMITTER_EMAIL="$email" \
  GIT_AUTHOR_DATE="$date" GIT_COMMITTER_DATE="$date" \
  git commit -m "$msg"
}

git config user.email "alex@vaultline.io"
git config user.name "Alex Chen"

# ── COMMIT 1: Scaffold ────────────────────────────────────────────────────────
echo "  [1/13] Initial scaffold..."
git add README.md requirements.txt main.py
commit "Alex Chen" "alex@vaultline.io" "2024-06-01T09:00:00" \
"feat: initial Vaultline API scaffold

FastAPI app with health check and basic route structure.
PostgreSQL + SQLAlchemy session management."

# ── COMMIT 2: Auth + core ─────────────────────────────────────────────────────
echo "  [2/13] Auth and core utilities..."
git add src/auth/ src/core/database.py src/core/events.py src/utils/
commit "Alex Chen" "alex@vaultline.io" "2024-06-03T11:30:00" \
"feat(auth): JWT token generation and API key management

- Access + refresh token pair generation
- HMAC-SHA256 API key hashing
- Constant-time comparison to prevent timing attacks
- Exponential backoff retry utility"

# ── COMMIT 3: Payments + webhook (initial) ────────────────────────────────────
echo "  [3/13] Payment processor..."
git add src/payments/processor.py src/notifications/webhook.py
commit "Priya Sharma" "priya@vaultline.io" "2024-06-07T14:15:00" \
"feat(payments): core PaymentProcessor with charge + refund

Implements full charge lifecycle: authorize -> capture -> settle.
Refund supports full and partial amounts.
Webhook dispatch on settlement events.

VAULT-845: Initial payment processing implementation"

# ── COMMIT 4: Tests ───────────────────────────────────────────────────────────
echo "  [4/13] Unit tests..."
git add tests/
commit "Marcus Webb" "marcus@vaultline.io" "2024-06-10T10:00:00" \
"test: initial unit tests for PaymentProcessor

Coverage: 34% — well below 80% target.
Fee calculation + charge success path covered.
Refund tests stubbed pending DB mock setup.
Tracked in VAULT-1055."

# ── HOTFIX 1: Webhook signature ───────────────────────────────────────────────
echo "  [5/13] Hotfix: webhook signature fix..."
git checkout -b hotfix/webhook-signature-fix

# Append the signature verification function to webhook.py
cat >> src/notifications/webhook.py << 'PYEOF'


def verify_webhook_signature(payload_body: bytes, sig_header: str, secret: str) -> bool:
    """
    Verify incoming webhook signature (merchant-side helper).
    Fixes VAULT-998: signature mismatch on redirect endpoints.

    Usage in your server:
        is_valid = verify_webhook_signature(request.body, request.headers["X-Vaultline-Signature-256"], secret)
    """
    import hashlib, hmac as _hmac
    expected = "sha256=" + _hmac.new(secret.encode(), payload_body, hashlib.sha256).hexdigest()
    return _hmac.compare_digest(expected, sig_header)
PYEOF

git add src/notifications/webhook.py
commit "Priya Sharma" "priya@vaultline.io" "2024-06-12T16:45:00" \
"hotfix(webhook): fix signature verification for redirect endpoints

VAULT-998: Merchants using redirect-based endpoints reported
signature mismatch errors. Added verify_webhook_signature() helper
for merchant-side verification.

Severity: MEDIUM — affected ~12% of enterprise webhook endpoints."

git checkout master
git merge hotfix/webhook-signature-fix --no-ff \
  -m "Merge hotfix/webhook-signature-fix into master — VAULT-998"
echo "  Hotfix/webhook-signature-fix merged."

# ── COMMIT 5: Rate limiter ────────────────────────────────────────────────────
echo "  [6/13] Rate limiter..."
git add src/core/rate_limiter.py
commit "Alex Chen" "alex@vaultline.io" "2024-06-15T09:20:00" \
"feat(core): Redis-backed sliding window rate limiter

Implements per-merchant rate limiting with plan-based tiers.
Falls back to in-memory store in dev environment.
Adds X-RateLimit-* headers to all responses.

VAULT-912: Rate limiting for API endpoints"

# ── FEATURE BRANCH: Disputes ──────────────────────────────────────────────────
echo "  [7/13] Feature: dispute management..."
git checkout -b feature/dispute-management

git add src/payments/disputes.py
commit "Priya Sharma" "priya@vaultline.io" "2024-06-18T13:00:00" \
"feat(disputes): DisputeManager scaffold for chargeback lifecycle

Implements open -> evidence -> resolve workflow.
Evidence submission stubbed pending S3 integration.
Ledger debit on loss outcome pending VAULT-1069.

VAULT-1067: Dispute management foundation"

echo "  [8/13] Feature: ledger..."
git add src/payments/ledger.py
commit "Marcus Webb" "marcus@vaultline.io" "2024-06-20T10:30:00" \
"feat(ledger): double-entry bookkeeping for fund movements

Implements immutable LedgerEntry for settlements, refunds,
and dispute debits. Finance-team reviewed and approved schema.

Requires 2-person review for any future changes per policy.
VAULT-1069: ledger debit on dispute loss"

git checkout master
echo "  Back on master, feature branch staged for later merge."

# ── HOTFIX 2: Refund race condition ───────────────────────────────────────────
echo "  [9/13] Hotfix: refund race condition..."
git checkout -b hotfix/refund-race-condition

# Patch the race condition comment in processor.py
python3 - << 'PYEOF'
import re
content = open("src/payments/processor.py").read()
old = "            # FIXME: race condition here when two refunds submitted simultaneously\n            # Tracked in VAULT-1043 — needs distributed lock"
new = """            # VAULT-1043: Distributed lock prevents concurrent refund double-spend
            # Redis SETNX with 30s TTL as advisory lock per payment_id
            lock_key = f"refund_lock:{payment_id}"
            lock_acquired = self._acquire_lock(lock_key, ttl_seconds=30)
            if not lock_acquired:
                raise PaymentError(f"Refund already in progress for {payment_id}")"""
if old in content:
    open("src/payments/processor.py", "w").write(content.replace(old, new))
    print("  Patched processor.py")
else:
    print("  WARNING: patch target not found — skipping")
PYEOF

# Also add lock methods to stubs
python3 - << 'PYEOF'
content = open("src/payments/processor.py").read()
old = "    def _blacklist_payment_method(self, mid): pass        # stub"
new = "    def _blacklist_payment_method(self, mid): pass        # stub\n    def _acquire_lock(self, key: str, ttl_seconds: int) -> bool: pass  # Redis SETNX\n    def _release_lock(self, key: str): pass                             # Redis DEL"
if old in content:
    open("src/payments/processor.py", "w").write(content.replace(old, new))
    print("  Added lock stubs")
PYEOF

git add src/payments/processor.py
commit "Alex Chen" "alex@vaultline.io" "2024-06-22T22:15:00" \
"hotfix(payments): distributed lock for concurrent refund race condition

VAULT-1043: Two simultaneous refund requests for the same payment_id
could both pass the amount validation check before either committed,
resulting in double-refunds exceeding the original charge amount.

Fix: Redis SETNX advisory lock with 30s TTL per payment_id.
Lock released after DB commit or on exception.

Severity: HIGH — reported by 3 enterprise merchants in production."

git checkout master
git merge hotfix/refund-race-condition --no-ff \
  -m "Merge hotfix/refund-race-condition — VAULT-1043"
echo "  Hotfix/refund-race-condition merged."

# ── COMMIT 6: Migrations ──────────────────────────────────────────────────────
echo "  [10/13] Database migrations..."
git add migrations/
commit "Marcus Webb" "marcus@vaultline.io" "2024-06-23T11:00:00" \
"feat(migrations): SQL schema for merchants, payments, disputes, API keys

001: Initial merchants, payments, refunds schema
002: Disputes and evidence tables (VAULT-1067)
003: API keys table + rate limit tier columns"

# ── COMMIT 7: Processor pagination ───────────────────────────────────────────
echo "  [11/13] Payment pagination..."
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
PYEOF

git add src/payments/processor.py
commit "Priya Sharma" "priya@vaultline.io" "2024-06-25T14:00:00" \
"feat(payments): add list_payments with cursor pagination stub

VAULT-1078: Merchants need paginated payment history endpoint.
Using keyset pagination for perf — offset pagination will not scale
past ~50k records per merchant."

# ── COMMIT 8: Webhook async stubs ─────────────────────────────────────────────
echo "  [12/13] Webhook async queue stubs..."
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

# ── COMMIT 9: Scripts ─────────────────────────────────────────────────────────
echo "  [13/13] Utility scripts..."
git add scripts/
commit "Marcus Webb" "marcus@vaultline.io" "2024-06-28T16:00:00" \
"chore(scripts): seed demo data + health check helpers"

# ── MERGE feature/dispute-management ─────────────────────────────────────────
git merge feature/dispute-management --no-ff \
  -m "Merge feature/dispute-management — VAULT-1067, VAULT-1069

Brings in DisputeManager and Ledger from feature branch.
Ready for integration testing.

Co-authored-by: Priya Sharma <priya@vaultline.io>
Co-authored-by: Marcus Webb <marcus@vaultline.io>"

echo ""
echo "==========================================="
echo "  Done! Git history:"
echo "==========================================="
git log --oneline --graph --all
echo ""
echo "Authors:"
git log --format="%an" | sort | uniq -c | sort -rn
echo ""
echo "Files:"
find . -not -path './.git/*' -name '*.py' -o -name '*.sql' -o -name '*.md' | sort
echo ""
echo "Ready to demo with Gitrama!"
