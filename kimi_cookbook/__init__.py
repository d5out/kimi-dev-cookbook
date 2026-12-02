"""Kimi Dev Cookbook: production patterns for the Kimi API."""

from .client import get_model, make_client, resolve_base_url
from .redact import Redaction, redact

__all__ = ["make_client", "get_model", "resolve_base_url", "redact", "Redaction"]
__version__ = "0.1.0"
