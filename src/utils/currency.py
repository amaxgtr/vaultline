"""
Vaultline Currency Utilities
Handles multi-currency normalization, formatting, and conversion.

Owner: payments-team
Churn: MEDIUM — updated when adding new currency support
"""

from decimal import Decimal, InvalidOperation
from typing import Optional

# ISO 4217 — currencies with zero decimal places
ZERO_DECIMAL_CURRENCIES = {"JPY", "KRW", "VND", "BIF", "CLP", "GNF", "ISK",
                            "MGA", "PYG", "RWF", "UGX", "XAF", "XOF", "XPF"}

SUPPORTED_CURRENCIES = {
    "USD", "EUR", "GBP", "CAD", "AUD", "JPY", "CHF",
    "SEK", "NOK", "DKK", "NZD", "SGD", "HKD", "MXN", "BRL",
}


def normalize_amount(amount_cents: int, currency: str) -> Decimal:
    """
    Convert amount in smallest unit to major unit Decimal.
    JPY and similar stay as-is (no decimal places).

    >>> normalize_amount(1000, "USD")
    Decimal('10.00')
    >>> normalize_amount(1000, "JPY")
    Decimal('1000')
    """
    currency = currency.upper()
    if currency not in SUPPORTED_CURRENCIES:
        raise UnsupportedCurrencyError(f"Currency not supported: {currency}")

    if currency in ZERO_DECIMAL_CURRENCIES:
        return Decimal(amount_cents)

    return Decimal(amount_cents) / Decimal(100)


def format_amount(amount_cents: int, currency: str) -> str:
    """Human-readable amount with currency symbol."""
    symbols = {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"}
    symbol = symbols.get(currency.upper(), currency.upper() + " ")
    major = normalize_amount(amount_cents, currency)
    if currency.upper() in ZERO_DECIMAL_CURRENCIES:
        return f"{symbol}{int(major):,}"
    return f"{symbol}{major:,.2f}"


class UnsupportedCurrencyError(ValueError):
    pass
