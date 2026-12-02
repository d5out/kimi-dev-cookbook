"""Redact UK PII locally, ask Kimi, then restore the real values locally.

The model only ever sees placeholders like [NHS_NUMBER_1].
"""
import _path  # noqa: F401
from kimi_cookbook import get_model, make_client, redact

note = (
    "Patient Jane Example, NHS number 943 476 5919, email jane.example@example.com, "
    "mobile 07700 900123, postcode SW1A 1AA. Refund GBP 420 to sort code 12-34-56 12345678. "
    "Please draft a short, polite email confirming the refund and the next appointment."
)

r = redact(note)
print("Sent to the model:\n", r.text, "\n")

client = make_client()
resp = client.chat.completions.create(
    model=get_model(),
    messages=[
        {"role": "system", "content": "Keep every [PLACEHOLDER] exactly as written."},
        {"role": "user", "content": r.text},
    ],
)
print("Restored answer:\n", r.restore(resp.choices[0].message.content))
