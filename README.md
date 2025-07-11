# Vaultline

**Payment processing infrastructure for modern businesses.**

A fintech API handling charge, refund, and webhook lifecycle for merchants.
Built with FastAPI, PostgreSQL, and Redis.

## Stack

| Layer | Tech |
|---|---|
| API | FastAPI 0.111 |
| Database | PostgreSQL + SQLAlchemy |
| Auth | JWT (HS256) + API keys |
| Events | Redis Streams |
| Gateway | Stripe / Adyen |

## Quick Start

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

API docs available at `http://localhost:8000/docs`

## Project Structure

```
vaultline/
├── main.py                      # FastAPI app entry point
├── src/
│   ├── payments/
│   │   └── processor.py         # Core payment engine (HIGH CHURN)
│   ├── auth/
│   │   └── tokens.py            # JWT + API key management
│   ├── core/
│   │   ├── database.py          # SQLAlchemy sessions
│   │   └── events.py            # Internal event bus
│   ├── utils/
│   │   ├── retry.py             # Exponential backoff
│   │   └── currency.py          # Multi-currency support
│   └── notifications/
│       └── webhook.py           # Webhook delivery (HIGH CHURN)
├── tests/
│   └── unit/
│       └── test_processor.py    # Payment processor tests (34% coverage)
└── migrations/                  # Alembic migrations
```

## Known Issues

- `VAULT-1043`: Race condition in concurrent refunds — needs distributed lock
- `VAULT-998`: Webhook signature mismatch on redirect endpoints  
- `VAULT-901`: Webhook delivery is synchronous — blocks request thread
- `VAULT-887`: JWT revocation not implemented
- `VAULT-892`: Fee config should move to config service

## feat(payments): PaymentProcessor charge and capture flow

Updated: 2026-03-28

## feat(payments): currency validation and conversion helpers

Updated: 2026-03-28

## feat(auth): middleware request authentication pipeline � VAULT-1008

Updated: 2026-03-28

## feat(payments): currency validation and conversion helpers

Updated: 2026-03-28

## chore: Makefile for common development commands � VAULT-1016

Updated: 2026-03-28

## feat(payments): PaymentProcessor charge and capture flow � VAULT-1017

Updated: 2026-03-28

## chore: Docker compose for local Postgres and Redis

Updated: 2026-03-28

## test: integration test scaffold for payment flows

Updated: 2026-03-28

## feat(core): database connection pooling with health checks

Updated: 2026-03-28

## chore: Docker compose for local Postgres and Redis � VAULT-1034

Updated: 2026-03-28

## test: integration test scaffold for payment flows

Updated: 2026-03-28
