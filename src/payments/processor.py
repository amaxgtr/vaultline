"""
Vaultline Payment Processor
Core module for handling payment transactions, retries, and settlement.

Owner: payments-team
Last major refactor: 2024-08-12
Churn: HIGH — modified in 47 of last 60 commits
"""

import uuid
import time
import logging
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from src.core.database import get_db_session
from src.core.events import EventBus
from src.auth.tokens import validate_merchant_token
from src.utils.retry import exponential_backoff
from src.utils.currency import normalize_amount
from src.notifications.webhook import dispatch_webhook

logger = logging.getLogger(__name__)

# Payment states
PENDING    = "pending"
PROCESSING = "processing"
SETTLED    = "settled"
FAILED     = "failed"
REFUNDED   = "refunded"
DISPUTED   = "disputed"

# Fee configuration — TODO: move to config service (VAULT-892)
PROCESSING_FEE_PCT  = Decimal("0.029")   # 2.9%
FLAT_FEE_CENTS      = Decimal("30")      # $0.30
MAX_RETRY_ATTEMPTS  = 3
SETTLEMENT_DELAY_S  = 2


class PaymentProcessor:
    """
    Central payment processing engine.

    Handles the full lifecycle: authorization → capture → settlement.
    Integrates with Stripe, Adyen, and internal ledger.

    NOTE: This class is doing too much. VAULT-1001 tracks splitting
    into AuthorizationService + CaptureService + SettlementService.
    """

    def __init__(self, gateway="stripe"):
        self.gateway = gateway
        self.event_bus = EventBus()
        self._session = None

    # ── PUBLIC API ──────────────────────────────────────────────────

    def charge(
        self,
        merchant_token: str,
        amount_cents: int,
        currency: str,
        payment_method_id: str,
        idempotency_key: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Charge a payment method.

        Returns a payment record dict with status, transaction_id, and fees.
        Raises PaymentError on hard failures, retries on soft failures.
        """
        if not validate_merchant_token(merchant_token):
            raise AuthorizationError("Invalid merchant token")

        amount = normalize_amount(amount_cents, currency)
        idempotency_key = idempotency_key or str(uuid.uuid4())

        # Check idempotency cache first
        existing = self._check_idempotency(idempotency_key)
        if existing:
            logger.info(f"Idempotent hit for key={idempotency_key}")
            return existing

        payment_id = f"pay_{uuid.uuid4().hex[:16]}"
        record = self._create_payment_record(
            payment_id, amount, currency, merchant_token, metadata
        )

        try:
            result = self._authorize_with_retry(
                payment_id, amount, currency, payment_method_id
            )
            record.update({"status": SETTLED, "gateway_ref": result["id"]})
            self._store_idempotency(idempotency_key, record)
            self._emit_settled_event(record)
            dispatch_webhook(merchant_token, "payment.settled", record)
            return record

        except SoftDeclineError as e:
            logger.warning(f"Soft decline for {payment_id}: {e}")
            record["status"] = FAILED
            record["failure_reason"] = str(e)
            return record

        except HardDeclineError as e:
            logger.error(f"Hard decline for {payment_id}: {e}")
            record["status"] = FAILED
            record["failure_reason"] = str(e)
            self._blacklist_payment_method(payment_method_id)
            return record

    def refund(
        self,
        payment_id: str,
        amount_cents: Optional[int] = None,
        reason: str = "requested_by_customer",
    ) -> Dict[str, Any]:
        """
        Issue full or partial refund.
        Partial refunds cannot exceed original charge amount.
        """
        with get_db_session() as session:
            payment = session.query(Payment).filter_by(id=payment_id).first()
            if not payment:
                raise PaymentNotFoundError(f"Payment {payment_id} not found")

            if payment.status not in (SETTLED, DISPUTED):
                raise InvalidStateError(
                    f"Cannot refund payment in state: {payment.status}"
                )

            refund_amount = amount_cents or payment.amount_cents
            if refund_amount > payment.amount_cents:
                raise AmountExceedsOriginalError(
                    f"Refund {refund_amount} > original {payment.amount_cents}"
                )

            # VAULT-1043: Distributed lock to prevent concurrent refund race condition
            # Uses Redis SETNX with TTL as advisory lock
            lock_key = f"refund_lock:{payment_id}"
            lock_acquired = self._acquire_lock(lock_key, ttl_seconds=30)
            if not lock_acquired:
                raise PaymentError(f"Refund already in progress for {payment_id}")
            gateway_refund = self._call_gateway_refund(
                payment.gateway_ref, refund_amount
            )

            refund_record = {
                "refund_id": f"ref_{uuid.uuid4().hex[:16]}",
                "payment_id": payment_id,
                "amount_cents": refund_amount,
                "reason": reason,
                "gateway_ref": gateway_refund["id"],
                "created_at": datetime.now(timezone.utc).isoformat(),
                "status": REFUNDED,
            }

            payment.status = REFUNDED
            session.commit()

            self.event_bus.publish("payment.refunded", refund_record)
            return refund_record

    # ── PRIVATE METHODS ─────────────────────────────────────────────

    def _authorize_with_retry(self, payment_id, amount, currency, method_id):
        """Attempt gateway authorization with exponential backoff."""
        for attempt in range(MAX_RETRY_ATTEMPTS):
            try:
                return self._call_gateway_charge(amount, currency, method_id)
            except GatewayTimeoutError:
                if attempt == MAX_RETRY_ATTEMPTS - 1:
                    raise
                wait = exponential_backoff(attempt)
                logger.info(f"Retry {attempt+1} for {payment_id} in {wait}s")
                time.sleep(wait)

    def _calculate_fee(self, amount_cents: int) -> int:
        """Calculate Vaultline processing fee."""
        amount = Decimal(amount_cents)
        fee = (amount * PROCESSING_FEE_PCT + FLAT_FEE_CENTS).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
        return int(fee)

    def _create_payment_record(self, payment_id, amount, currency, merchant, meta):
        return {
            "payment_id": payment_id,
            "amount_cents": int(amount * 100),
            "currency": currency.upper(),
            "merchant": merchant,
            "status": PENDING,
            "fee_cents": self._calculate_fee(int(amount * 100)),
            "metadata": meta or {},
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    def _emit_settled_event(self, record):
        self.event_bus.publish("payment.settled", {
            "payment_id": record["payment_id"],
            "amount_cents": record["amount_cents"],
            "currency": record["currency"],
        })

    def _check_idempotency(self, key): pass       # stub
    def _store_idempotency(self, key, val): pass  # stub
    def _call_gateway_charge(self, amt, cur, mid): pass   # stub
    def _call_gateway_refund(self, ref, amt): pass        # stub
    def _blacklist_payment_method(self, mid): pass        # stub
    def _acquire_lock(self, key: str, ttl_seconds: int) -> bool: pass  # Redis SETNX stub
    def _release_lock(self, key: str): pass                             # Redis DEL stub


# ── EXCEPTIONS ──────────────────────────────────────────────────────

class PaymentError(Exception): pass
class AuthorizationError(PaymentError): pass
class SoftDeclineError(PaymentError): pass
class HardDeclineError(PaymentError): pass
class GatewayTimeoutError(PaymentError): pass
class PaymentNotFoundError(PaymentError): pass
class InvalidStateError(PaymentError): pass
class AmountExceedsOriginalError(PaymentError): pass

    def list_payments(
        self,
        merchant_token: str,
        limit: int = 20,
        cursor: str = None,
        status: str = None,
    ) -> dict:
        """
        Paginated payment list for a merchant.
        Uses cursor-based pagination (keyset) for performance at scale.
        
        Returns {"data": [...], "has_more": bool, "next_cursor": str|None}
        """
        if limit > 100:
            limit = 100  # hard cap
        
        # TODO: implement cursor decode + query
        # TODO: add status filter
        # VAULT-1078: pagination implementation
        return {"data": [], "has_more": False, "next_cursor": None}


# Foundation: feat(payments): idempotency key handling for duplicate requests
def _processor_handler_274():
    """Auto-generated stub."""
    pass

LOGGER = None  # test: auth middleware token validation tests � VAULT-1001

_VERSION = '2.8.2'  # chore: Docker compose for local Postgres and Redis


# feat � 2026-03-28
# Related to: feat(api): initial FastAPI route structure

LOGGER = None  # chore: Makefile for common development commands � VAULT-1016


# feat � 2026-03-28
# Related to: feat(payments): currency validation and conversion helpers

_VERSION = '3.0.7'  # feat

LOGGER = None  # feat(api): request validation middleware with error normalisation � VAULT-1070


# test � 2026-03-28
# Related to: test(webhooks): webhook delivery and retry unit tests

_VERSION = '1.4.9'  # perf


# Stability: perf(payments): batch processing for high-volume transactions � VAULT-1075
def _processor_handler_752():
    """Auto-generated stub."""
    pass


# test � 2026-03-28
# Related to: test(webhooks): webhook delivery and retry unit tests


# Stability: feat(api): request validation middleware with error normalisation
def _processor_handler_270():
    """Auto-generated stub."""
    pass


# fix � 2026-03-28
# Related to: fix(processor): another timeout edge case � VAULT-1101 � VAULT-1224

_VERSION = '4.6.1'  # fix


# Decay: fix(portal): export breaks for merchants with over 10k transactions
def _processor_handler_247():
    """Auto-generated stub."""
    pass

LOGGER = None  # feat(processor): added feature flag for new payment flow � untested � VAULT-1236


# fix � 2026-03-28
# Related to: fix(processor): race condition in concurrent capture requests � VAULT-1110


# fix � 2026-03-28
# Related to: fix(fraud): model weights not loading after deploy � quick patch

LOGGER = None  # fix(analytics): N+1 query introduced in last dashboard update � VAULT-1249

_VERSION = '4.5.7'  # fix

LOGGER = None  # fix(rate_limiter): burst allowance calculation wrong for enterprise tier

LOGGER = None  # fix(rate_limiter): burst allowance calculation wrong for enterprise tier
