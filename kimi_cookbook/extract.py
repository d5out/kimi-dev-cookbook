"""Structured extraction with JSON mode plus local validation.

Kimi supports `response_format={"type": "json_object"}`. JSON mode guarantees
valid JSON, not a correct schema, so we validate locally and retry once with
the validation errors fed back to the model.
"""

from __future__ import annotations

import json
from typing import Any

# Field name -> (python type(s), required)
INVOICE_SCHEMA: dict[str, tuple[tuple[type, ...], bool]] = {
    "supplier_name": ((str,), True),
    "invoice_number": ((str,), True),
    "invoice_date": ((str,), True),  # ISO 8601
    "currency": ((str,), True),  # ISO 4217
    "total_amount": ((int, float), True),
    "vat_amount": ((int, float, type(None)), False),
    "line_items": ((list,), True),
}


def validate(data: Any, schema: dict = INVOICE_SCHEMA) -> list[str]:
    errors = []
    if not isinstance(data, dict):
        return ["top level must be a JSON object"]
    for key, (types, required) in schema.items():
        if key not in data:
            if required:
                errors.append(f"missing field {key}")
            continue
        if not isinstance(data[key], types) or isinstance(data[key], bool):
            errors.append(f"{key} has wrong type {type(data[key]).__name__}")
    cur = data.get("currency")
    if isinstance(cur, str) and (len(cur) != 3 or not cur.isupper()):
        errors.append("currency must be a 3-letter uppercase ISO 4217 code")
    return errors


SYSTEM = (
    "You extract data from invoices. Reply with ONE JSON object only, with keys: "
    + ", ".join(INVOICE_SCHEMA)
    + ". Dates as YYYY-MM-DD. Amounts as numbers without currency symbols. "
    "line_items is a list of {description, quantity, unit_price}. "
    "Use null for values that are not in the document; never guess."
)


def extract_invoice(client, model: str, document_text: str, retries: int = 1) -> dict:
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": document_text},
    ]
    for attempt in range(retries + 1):
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"},
        )
        raw = resp.choices[0].message.content or ""
        try:
            data = json.loads(raw)
            errors = validate(data)
        except json.JSONDecodeError as exc:
            data, errors = None, [f"invalid JSON: {exc}"]
        if not errors:
            return data
        if attempt < retries:
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": "Fix these problems and reply with JSON only: " + "; ".join(errors)},
            ]
    raise ValueError(f"Extraction failed validation: {errors}")
