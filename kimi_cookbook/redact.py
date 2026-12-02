"""Reversible PII redaction for UK financial and health data.

Pattern: redact locally -> send placeholders to the model -> restore locally.
The model never sees the real identifiers, which keeps the prompt out of
scope for most personal-data concerns (UK GDPR data minimisation) while the
user still gets an answer that mentions the real values.

Covered identifiers:
  EMAIL, UK_PHONE, NI_NUMBER, NHS_NUMBER (checksum-validated), IBAN
  (mod-97 validated), SORT_CODE_ACCOUNT, UK_POSTCODE, CARD (Luhn-validated)

This is a teaching example, not a certified DLP tool: test it on your own data.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


def _nhs_valid(digits: str) -> bool:
    if len(digits) != 10 or not digits.isdigit():
        return False
    total = sum(int(d) * w for d, w in zip(digits[:9], range(10, 1, -1)))
    check = 11 - (total % 11)
    if check == 11:
        check = 0
    return check != 10 and check == int(digits[9])


def _iban_valid(raw: str) -> bool:
    s = raw.replace(" ", "").upper()
    if not 15 <= len(s) <= 34:
        return False
    s = s[4:] + s[:4]
    num = "".join(str(int(c, 36)) for c in s)
    return int(num) % 97 == 1


def _luhn_valid(raw: str) -> bool:
    digits = [int(c) for c in raw if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


# Order matters: longer / more specific patterns first.
_RULES: list[tuple[str, re.Pattern[str], object]] = [
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"), None),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?\b"), _iban_valid),
    ("CARD", re.compile(r"\b(?:\d[ -]?){12,18}\d\b"), _luhn_valid),
    (
        "SORT_CODE_ACCOUNT",
        re.compile(r"\b\d{2}-\d{2}-\d{2}[ ,/]+\d{8}\b"),
        None,
    ),
    (
        "NHS_NUMBER",
        re.compile(r"\b\d{3}[ -]?\d{3}[ -]?\d{4}\b"),
        lambda m: _nhs_valid(re.sub(r"\D", "", m)),
    ),
    (
        "NI_NUMBER",
        re.compile(
            r"\b(?!BG|GB|NK|KN|TN|NT|ZZ)[A-CEGHJ-PR-TW-Z][A-CEGHJ-NPR-TW-Z]"
            r" ?\d{2} ?\d{2} ?\d{2} ?[A-D]\b",
            re.IGNORECASE,
        ),
        None,
    ),
    ("UK_PHONE", re.compile(r"(?<!\w)(?:\+44\s?7\d{3}|07\d{3})\s?\d{3}\s?\d{3}\b"), None),
    (
        "UK_POSTCODE",
        re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}\b"),
        None,
    ),
]


@dataclass
class Redaction:
    text: str
    mapping: dict[str, str] = field(default_factory=dict)

    def restore(self, model_output: str) -> str:
        """Put the real values back into text produced by the model."""
        out = model_output
        # Longest placeholder first so [EMAIL_10] is not clobbered by [EMAIL_1].
        for token in sorted(self.mapping, key=len, reverse=True):
            out = out.replace(token, self.mapping[token])
        return out


def redact(text: str) -> Redaction:
    mapping: dict[str, str] = {}
    seen: dict[str, str] = {}
    counters: dict[str, int] = {}

    for label, pattern, validator in _RULES:

        def _sub(m: re.Match[str], label: str = label, validator=validator) -> str:
            value = m.group(0)
            if value.startswith("[") and value.endswith("]"):
                return value
            if validator is not None and not validator(value):
                return value
            if value in seen:
                return seen[value]
            counters[label] = counters.get(label, 0) + 1
            token = f"[{label}_{counters[label]}]"
            seen[value] = token
            mapping[token] = value
            return token

        text = pattern.sub(_sub, text)

    return Redaction(text=text, mapping=mapping)
