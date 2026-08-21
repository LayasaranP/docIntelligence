from __future__ import annotations

from typing import Dict, Any

from llm_gateway.config.models import LangSmithConfig


class PrivacyFilter:
    """Filters sensitive data from headers, content, and metadata."""

    SENSITIVE_HEADERS = {
        "authorization",
        "x-api-key",
        "cookie",
        "set-cookie",
        "proxy-authorization",
    }

    @classmethod
    def filter_headers(cls, headers: Dict[str, str]) -> Dict[str, str]:
        """Redacts sensitive headers."""
        return {
            k: ("[REDACTED]" if k.lower() in cls.SENSITIVE_HEADERS else v)
            for k, v in headers.items()
        }

    @classmethod
    def filter_content(cls, text: str, config: LangSmithConfig) -> str:
        """Truncates or redacts content based on configuration."""
        if not text:
            return text
        if config.redact_pii_in_traces:
            return "[REDACTED]"
        if len(text) > 10000:
            return text[:5000] + "\n...[TRUNCATED]...\n" + text[-5000:]
        return text

    @classmethod
    def filter_metadata(cls, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Removes secrets and credentials from metadata."""
        filtered = {}
        for k, v in metadata.items():
            if "secret" in k.lower() or "password" in k.lower() or "token" in k.lower():
                filtered[k] = "[REDACTED]"
            elif isinstance(v, dict):
                filtered[k] = cls.filter_metadata(v)
            else:
                filtered[k] = v
        return filtered
