from __future__ import annotations

import json
import logging
import re
from typing import ClassVar

from cryptography.fernet import Fernet
from upstash_redis.asyncio import Redis

from llm_gateway.config.models import PIIDetectorConfig
from llm_gateway.middleware.base import Middleware, GatewayRequest, GatewayResponse, CallNext

logger = logging.getLogger(__name__)


class PIIRedactorMiddleware(Middleware):
    BUILTIN_PATTERNS: ClassVar[dict[str, re.Pattern]] = {
        "SSN": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "EMAIL": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
        "PHONE": re.compile(r"(\+1)?[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"),
        "CREDIT_CARD": re.compile(r"\b(?:\d{4}[- ]?){3}\d{4}\b"),
        "API_TOKEN": re.compile(
            r"\b(sk-[a-zA-Z0-9]{20,}|ghp_[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16}|(?i:Bearer\s+[A-Za-z0-9\-\._~+\/]+={0,2}))\b"
        ),
    }

    def __init__(self, config: PIIDetectorConfig, redis: Redis | None = None):
        self.config = config
        self.redis = redis
        key = getattr(config, "encryption_key", None) or getattr(config, "fernet_key", None)
        if not key:
            key = Fernet.generate_key().decode()
            try:
                self.config.encryption_key = key
            except Exception:
                pass
        if isinstance(key, str):
            key = key.encode()
        self.fernet = Fernet(key)
        self.fernet_key = key

        self._nlp = None
        if getattr(config, "use_ner", False):
            try:
                import spacy
                self._nlp = spacy.load("en_core_web_sm")
            except Exception:
                logger.warning("spaCy not available or model not found. NER disabled.")

    @property
    def name(self) -> str:
        return "pii_redactor"

    @property
    def enabled(self) -> bool:
        return getattr(self.config, "enabled", True)

    async def process_request(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        return await self(request, call_next)

    async def __call__(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        if not self.enabled:
            return await call_next(request)

        mapping: dict[str, str] = {}
        counter = 1

        def _replacer(match: re.Match, pii_type: str) -> str:
            nonlocal counter
            original_value = match.group(0)
            placeholder = f"<PII_{pii_type}_{counter}>"
            mapping[placeholder] = original_value
            counter += 1
            return placeholder

        patterns = dict(self.BUILTIN_PATTERNS) if getattr(self.config, "builtin_patterns", True) else {}
        custom_patterns = getattr(self.config, "custom_patterns", [])
        if custom_patterns:
            for custom in custom_patterns:
                p_name = getattr(custom, "name", str(custom.get("name", "CUSTOM") if isinstance(custom, dict) else "CUSTOM"))
                p_regex = getattr(custom, "pattern", None) or getattr(custom, "regex", None)
                if not p_regex and isinstance(custom, dict):
                    p_regex = custom.get("pattern") or custom.get("regex")
                if p_regex:
                    patterns[p_name] = re.compile(p_regex)

        if hasattr(request, "messages") and request.messages:
            for msg in request.messages:
                if isinstance(msg, dict) and "content" in msg and isinstance(msg["content"], str):
                    text = msg["content"]
                    for pii_type, pattern in patterns.items():
                        text = pattern.sub(lambda m, t=pii_type: _replacer(m, t), text)

                    if self._nlp:
                        doc = self._nlp(text)
                        for ent in doc.ents:
                            if ent.label_ in ("PERSON", "ORG", "GPE", "LOC"):
                                original_value = ent.text
                                placeholder = f"<PII_{ent.label_}_{counter}>"
                                mapping[placeholder] = original_value
                                counter += 1
                                text = text.replace(original_value, placeholder)

                    msg["content"] = text

        req_id = getattr(request, "request_id", None) or getattr(request, "id", "default")
        tenant_id = getattr(request, "tenant_id", "") or "default"
        prefix = getattr(self.config, "prefix", "gw:pii")

        if mapping and self.redis:
            encrypted_map = self.fernet.encrypt(json.dumps(mapping).encode())
            redis_key = f"{prefix}:session:{tenant_id}:{req_id}"
            ttl = getattr(self.config, "rehydration_ttl_seconds", 300)
            await self.redis.set(redis_key, encrypted_map, ex=ttl)

        return await call_next(request)
