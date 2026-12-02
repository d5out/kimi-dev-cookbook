"""Tool calling: quote + screen a cross-border payment with local, auditable rules."""
import json

import _path  # noqa: F401
from kimi_cookbook import get_model, make_client
from kimi_cookbook.payments import REGISTRY, TOOLS
from kimi_cookbook.tools import run_tool_loop

audit: list[dict] = []
answer = run_tool_loop(
    make_client(),
    get_model(),
    messages=[
        {
            "role": "system",
            "content": "You are a payments assistant. Always screen a payment before quoting it as "
            "ready to send. Never invent rates: only use tool results.",
        },
        {"role": "user", "content": "I want to send GBP 12,500 to a supplier in Kenya to pay an invoice. "
         "How many KES will they get, and is anything needed from me?"},
    ],
    tools=TOOLS,
    registry=REGISTRY,
    audit_log=audit,
)
print(answer)
print("\nAudit trail:")
print(json.dumps(audit, indent=2, ensure_ascii=False))
