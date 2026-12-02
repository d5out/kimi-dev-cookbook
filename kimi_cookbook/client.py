"""Kimi API client setup.

The Kimi API (Moonshot AI) is OpenAI-compatible, so the official `openai`
Python SDK works unchanged: point `base_url` at Moonshot and pass a Kimi key.

Two regions exist and keys are NOT interchangeable between them:
  - global : https://api.moonshot.ai/v1   (keys from platform.moonshot.ai)
  - china  : https://api.moonshot.cn/v1   (keys from platform.moonshot.cn)
"""

from __future__ import annotations

import os

BASE_URLS = {
    "global": "https://api.moonshot.ai/v1",
    "china": "https://api.moonshot.cn/v1",
}

# Model IDs change as Moonshot ships new versions. Run
# `python examples/00_list_models.py` and set KIMI_MODEL to override.
DEFAULT_MODEL = "kimi-k3"


def get_model() -> str:
    return os.environ.get("KIMI_MODEL", DEFAULT_MODEL)


def resolve_base_url(region: str | None = None) -> str:
    """KIMI_BASE_URL wins; otherwise pick by region (KIMI_REGION or 'global')."""
    explicit = os.environ.get("KIMI_BASE_URL")
    if explicit:
        return explicit.rstrip("/")
    region = (region or os.environ.get("KIMI_REGION") or "global").lower()
    if region not in BASE_URLS:
        raise ValueError(f"Unknown region {region!r}; use one of {sorted(BASE_URLS)}")
    return BASE_URLS[region]


def resolve_api_key() -> str:
    key = os.environ.get("KIMI_API_KEY") or os.environ.get("MOONSHOT_API_KEY")
    if not key:
        raise RuntimeError(
            "Set KIMI_API_KEY (or MOONSHOT_API_KEY). "
            "Copy .env.example to .env and fill it in - never commit the key."
        )
    return key


def make_client(region: str | None = None):
    """Return an `openai.OpenAI` client pointed at the Kimi API."""
    from openai import OpenAI  # imported lazily so tests run without network

    return OpenAI(api_key=resolve_api_key(), base_url=resolve_base_url(region))
