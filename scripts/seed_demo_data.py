#!/usr/bin/env python3
"""
Seed demo data for Vaultline development.
Creates test merchants, payments, and refunds.

Usage: python scripts/seed_demo_data.py
"""

import sys
import uuid
import random

DEMO_MERCHANTS = [
    {"id": "m_acme001", "name": "Acme Corp",         "plan": "growth",     "email": "billing@acme.com"},
    {"id": "m_shop002", "name": "ShopLocal Inc",     "plan": "starter",    "email": "ops@shoplocal.io"},
    {"id": "m_saas003", "name": "CloudBase SaaS",    "plan": "enterprise", "email": "payments@cloudbase.io"},
    {"id": "m_test004", "name": "Test Merchant",     "plan": "free",       "email": "dev@test.local"},
]

CURRENCIES   = ["USD", "EUR", "GBP", "CAD"]
PAYMENT_STATUSES = ["settled", "settled", "settled", "failed", "refunded"]  # weighted toward settled

def generate_payment(merchant_id: str) -> dict:
    return {
        "id":           f"pay_{uuid.uuid4().hex[:16]}",
        "merchant_id":  merchant_id,
        "amount_cents": random.choice([999, 1999, 4999, 9999, 19999, 49999]),
        "currency":     random.choice(CURRENCIES),
        "status":       random.choice(PAYMENT_STATUSES),
        "gateway":      "stripe",
        "gateway_ref":  f"ch_{uuid.uuid4().hex[:24]}",
    }

def seed():
    print("Seeding demo data...")
    for merchant in DEMO_MERCHANTS:
        print(f"  Merchant: {merchant['name']} ({merchant['plan']})")
        payments = [generate_payment(merchant["id"]) for _ in range(random.randint(5, 20))]
        settled  = [p for p in payments if p["status"] == "settled"]
        print(f"    {len(payments)} payments, {len(settled)} settled")
    print("Done. (Stub — add DB inserts for real seeding)")

if __name__ == "__main__":
    seed()
