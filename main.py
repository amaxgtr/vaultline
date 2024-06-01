"""
Vaultline API — Entry Point
FastAPI application with payment, refund, and merchant endpoints.

Owner: platform-team
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging

from src.payments.processor import PaymentProcessor, PaymentError, AuthorizationError
from src.auth.tokens import validate_merchant_token, generate_merchant_tokens, generate_api_key

logging.basicConfig(level=logging.INFO)
app = FastAPI(
    title="Vaultline API",
    description="Payment processing infrastructure for modern businesses",
    version="2.4.1",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── REQUEST MODELS ─────────────────────────────────────────────────

class ChargeRequest(BaseModel):
    amount_cents: int
    currency: str = "USD"
    payment_method_id: str
    idempotency_key: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class RefundRequest(BaseModel):
    payment_id: str
    amount_cents: Optional[int] = None
    reason: str = "requested_by_customer"


# ── DEPENDENCY ─────────────────────────────────────────────────────

def get_merchant(authorization: str = Header(...)) -> dict:
    """Extract and validate merchant JWT from Authorization header."""
    token = authorization.replace("Bearer ", "")
    payload = validate_merchant_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload


# ── ROUTES ─────────────────────────────────────────────────────────

@app.get("/health")
def health_check():
    return {"status": "ok", "version": "2.4.1"}


@app.post("/v1/charges")
def create_charge(
    body: ChargeRequest,
    merchant: dict = Depends(get_merchant),
    authorization: str = Header(...),
):
    """Process a new payment charge."""
    processor = PaymentProcessor()
    try:
        result = processor.charge(
            merchant_token=authorization.replace("Bearer ", ""),
            amount_cents=body.amount_cents,
            currency=body.currency,
            payment_method_id=body.payment_method_id,
            idempotency_key=body.idempotency_key,
            metadata=body.metadata,
        )
        return result
    except AuthorizationError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except PaymentError as e:
        raise HTTPException(status_code=402, detail=str(e))


@app.post("/v1/refunds")
def create_refund(
    body: RefundRequest,
    merchant: dict = Depends(get_merchant),
):
    """Issue a full or partial refund."""
    processor = PaymentProcessor()
    try:
        return processor.refund(
            payment_id=body.payment_id,
            amount_cents=body.amount_cents,
            reason=body.reason,
        )
    except PaymentError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/v1/auth/token")
def issue_token(merchant_id: str, scopes: list[str]):
    """Issue merchant access + refresh tokens."""
    access, refresh = generate_merchant_tokens(merchant_id, scopes)
    return {"access_token": access, "refresh_token": refresh, "token_type": "Bearer"}


@app.post("/v1/auth/api-keys")
def create_api_key(
    test_mode: bool = False,
    merchant: dict = Depends(get_merchant),
):
    """Generate a new API key for the authenticated merchant."""
    raw_key, key_hash = generate_api_key(merchant["sub"], test_mode)
    return {
        "api_key": raw_key,
        "key_hash": key_hash,
        "warning": "Store this key securely — it will not be shown again.",
    }
