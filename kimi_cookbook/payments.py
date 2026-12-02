"""Sample cross-border payment tools used by examples/03_tool_calling_payments.py.

All numbers are illustrative demo data, NOT live rates or real compliance
rules. Swap in your own rate feed and your firm's policy.
"""

from __future__ import annotations

from .tools import function_schema

# Demo mid-market rates vs GBP.
DEMO_RATES_PER_GBP = {"GBP": 1.0, "EUR": 1.17, "USD": 1.27, "CNY": 9.15, "KES": 164.0, "NGN": 1950.0}
DEMO_MARKUP = 0.004  # 0.4 % spread

# Demo policy values - not legal advice.
EDD_THRESHOLD_GBP = 10_000
DEMO_HIGH_RISK = {"IR", "KP", "MM"}  # illustrative only
ALLOWED_PURPOSES = {"invoice", "payroll", "tuition", "medical", "family_support", "other"}


def get_fx_quote(sell: str, buy: str, amount: float) -> dict:
    sell, buy = sell.upper(), buy.upper()
    if sell not in DEMO_RATES_PER_GBP or buy not in DEMO_RATES_PER_GBP:
        return {"error": f"unsupported currency pair {sell}/{buy}"}
    if amount <= 0:
        return {"error": "amount must be positive"}
    mid = DEMO_RATES_PER_GBP[buy] / DEMO_RATES_PER_GBP[sell]
    client_rate = mid * (1 - DEMO_MARKUP)
    return {
        "pair": f"{sell}/{buy}",
        "mid_rate": round(mid, 6),
        "client_rate": round(client_rate, 6),
        "sell_amount": round(amount, 2),
        "buy_amount": round(amount * client_rate, 2),
        "fee_bps": int(DEMO_MARKUP * 10_000),
        "source": "demo data",
    }


def screen_payment(destination_country: str, amount: float, currency: str, purpose: str) -> dict:
    cc = destination_country.upper()
    currency = currency.upper()
    if currency not in DEMO_RATES_PER_GBP:
        return {"error": f"unsupported currency {currency}"}
    amount_gbp = amount / DEMO_RATES_PER_GBP[currency]
    flags = []
    if cc in DEMO_HIGH_RISK:
        flags.append("destination on demo high-risk list: block and escalate")
    if amount_gbp >= EDD_THRESHOLD_GBP:
        flags.append(f"amount >= GBP {EDD_THRESHOLD_GBP:,}: enhanced due diligence")
    if purpose not in ALLOWED_PURPOSES:
        flags.append(f"purpose {purpose!r} not in allowed list: ask the client to clarify")
    decision = "block" if cc in DEMO_HIGH_RISK else ("review" if flags else "pass")
    return {"decision": decision, "amount_gbp_equiv": round(amount_gbp, 2), "flags": flags, "source": "demo policy"}


TOOLS = [
    function_schema(
        "get_fx_quote",
        "Get an indicative FX quote. Use ISO 4217 codes.",
        {
            "sell": {"type": "string", "description": "Currency the client sells, e.g. GBP"},
            "buy": {"type": "string", "description": "Currency the client buys, e.g. KES"},
            "amount": {"type": "number", "description": "Amount in the sell currency"},
        },
        ["sell", "buy", "amount"],
    ),
    function_schema(
        "screen_payment",
        "Run the firm's pre-payment screening rules. Always call before confirming a payment.",
        {
            "destination_country": {"type": "string", "description": "ISO 3166-1 alpha-2 code"},
            "amount": {"type": "number"},
            "currency": {"type": "string", "description": "ISO 4217 code of `amount`"},
            "purpose": {"type": "string", "enum": sorted(ALLOWED_PURPOSES)},
        },
        ["destination_country", "amount", "currency", "purpose"],
    ),
]

REGISTRY = {"get_fx_quote": get_fx_quote, "screen_payment": screen_payment}
