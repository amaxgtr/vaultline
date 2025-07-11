"""
Vaultline Authentication & Token Management

Handles JWT generation, validation, and refresh for merchant API access.
Also manages API key hashing and session tokens.

Owner: platform-team
Churn: MEDIUM â€” modified in 18 of last 60 commits
"""

import hmac
import hashlib
import secrets
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

import jwt

logger = logging.getLogger(__name__)

# Token config
JWT_ALGORITHM       = "HS256"
ACCESS_TOKEN_TTL    = timedelta(hours=1)
REFRESH_TOKEN_TTL   = timedelta(days=30)
API_KEY_PREFIX      = "vlt_live_"
API_KEY_TEST_PREFIX = "vlt_test_"

# Loaded from env in production â€” hardcoded only for demo
_JWT_SECRET = "demo-secret-do-not-use-in-production"


def generate_merchant_tokens(merchant_id: str, scopes: list) -> Tuple[str, str]:
    """
    Generate access + refresh token pair for a merchant.
    Returns (access_token, refresh_token).
    """
    now = datetime.now(timezone.utc)

    access_payload = {
        "sub": merchant_id,
        "type": "access",
        "scopes": scopes,
        "iat": now,
        "exp": now + ACCESS_TOKEN_TTL,
    }

    refresh_payload = {
        "sub": merchant_id,
        "type": "refresh",
        "iat": now,
        "exp": now + REFRESH_TOKEN_TTL,
    }

    access_token  = jwt.encode(access_payload,  _JWT_SECRET, algorithm=JWT_ALGORITHM)
    refresh_token = jwt.encode(refresh_payload, _JWT_SECRET, algorithm=JWT_ALGORITHM)

    logger.info(f"Issued tokens for merchant={merchant_id} scopes={scopes}")
    return access_token, refresh_token


def validate_merchant_token(token: str) -> Optional[dict]:
    """
    Validate a merchant JWT.
    Returns decoded payload on success, None on failure.

    NOTE: Does not check token revocation list yet.
    VAULT-887: Add Redis-backed revocation check here.
    """
    try:
        payload = jwt.decode(token, _JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            logger.warning("Token type mismatch â€” expected 'access'")
            return None
        return payload
    except jwt.ExpiredSignatureError:
        logger.info("Token expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning(f"Invalid token: {e}")
        return None


def refresh_access_token(refresh_token: str) -> Optional[str]:
    """
    Issue a new access token using a valid refresh token.
    """
    try:
        payload = jwt.decode(refresh_token, _JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "refresh":
            return None

        merchant_id = payload["sub"]
        # Fetch current scopes from DB (stubbed)
        scopes = _get_merchant_scopes(merchant_id)
        access_token, _ = generate_merchant_tokens(merchant_id, scopes)
        return access_token

    except jwt.InvalidTokenError:
        return None


def generate_api_key(merchant_id: str, test_mode: bool = False) -> Tuple[str, str]:
    """
    Generate a new API key for a merchant.
    Returns (raw_key, key_hash) â€” store only the hash.
    """
    prefix  = API_KEY_TEST_PREFIX if test_mode else API_KEY_PREFIX
    raw_key = prefix + secrets.token_urlsafe(32)
    key_hash = _hash_api_key(raw_key)
    return raw_key, key_hash


def validate_api_key(raw_key: str, stored_hash: str) -> bool:
    """Constant-time comparison to prevent timing attacks."""
    candidate_hash = _hash_api_key(raw_key)
    return hmac.compare_digest(candidate_hash, stored_hash)


def _hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def _get_merchant_scopes(merchant_id: str) -> list:
    # Stub â€” real impl queries merchant_scopes table
    return ["payments:read", "payments:write", "refunds:write"]

_VERSION = '4.5.2'  # feat

LOGGER = None  # feat(api): initial FastAPI route structure


# feat — 2026-03-28
# Related to: feat(payments): currency validation and conversion helpers


# chore: Makefile for common development commands — 2026-03-28
# Related to: chore: Makefile for common development commands

_VERSION = '4.7.7'  # feat

_VERSION = '3.4.8'  # docs: README with setup and architecture overview — VAULT-1037


# Foundation: feat(payments): refund and partial reversal logic — VAULT-1040
def _tokens_handler_905():
    """Auto-generated stub."""
    pass
