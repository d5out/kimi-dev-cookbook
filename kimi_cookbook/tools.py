"""A minimal, dependency-free tool-calling loop for the Kimi API.

Kimi uses the OpenAI `tools` / `tool_calls` format. The loop:
  1. send messages + tool schemas
  2. if the model asks for tools, run them locally and append the results
  3. repeat until the model answers in plain text (or max_turns is hit)

Keeping the business logic in local Python functions is the point in
production: rates, limits and screening rules stay deterministic and
auditable; the model only decides *which* tool to call and explains results.
"""

from __future__ import annotations

import json
from typing import Any, Callable

ToolFn = Callable[..., Any]


def run_tool_loop(
    client,
    model: str,
    messages: list[dict],
    tools: list[dict],
    registry: dict[str, ToolFn],
    max_turns: int = 6,
    audit_log: list[dict] | None = None,
    temperature: float | None = None,
) -> str:
    """Run the conversation until the model returns a final text answer.

    `audit_log`, if given, receives one entry per tool call (name, arguments,
    result) so every step can be stored for compliance review.
    """
    messages = list(messages)
    for _ in range(max_turns):
        kwargs = {"temperature": temperature} if temperature is not None else {}
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            **kwargs,
        )
        msg = resp.choices[0].message
        calls = getattr(msg, "tool_calls", None) or []
        if not calls:
            return msg.content or ""

        messages.append(
            {
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": c.id,
                        "type": "function",
                        "function": {"name": c.function.name, "arguments": c.function.arguments},
                    }
                    for c in calls
                ],
            }
        )
        for c in calls:
            name = c.function.name
            try:
                args = json.loads(c.function.arguments or "{}")
                fn = registry[name]
                result = fn(**args)
            except KeyError:
                result = {"error": f"unknown tool {name!r}"}
            except Exception as exc:  # report tool errors back to the model
                result = {"error": f"{type(exc).__name__}: {exc}"}
            if audit_log is not None:
                audit_log.append({"tool": name, "arguments": c.function.arguments, "result": result})
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": c.id,
                    "name": name,
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )
    raise RuntimeError(f"No final answer after {max_turns} turns")


def function_schema(name: str, description: str, properties: dict, required: list[str]) -> dict:
    """Small helper to build an OpenAI-style tool schema."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {"type": "object", "properties": properties, "required": required},
        },
    }
