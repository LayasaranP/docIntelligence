from __future__ import annotations

import json
import logging
from cryptography.fernet import Fernet, InvalidToken
from upstash_redis.asyncio import Redis

from llm_gateway.config.models import PIIDetectorConfig
from llm_gateway.middleware.base import Middleware, GatewayRequest, GatewayResponse, CallNext

logger = logging.getLogger(__name__)


class PIIRehydratorMiddleware(Middleware):
    def __init__(self, config: PIIDetectorConfig, redis: Redis | None = None, fernet_key: bytes | str | None = None):
        self.config = config
        self.redis = redis
        key = fernet_key or getattr(config, "encryption_key", None) or getattr(config, "fernet_key", None)
        if not key:
            raise ValueError("PIIDetectorConfig must have an encryption key for rehydration")
        if isinstance(key, str):
            key = key.encode()
        self.fernet = Fernet(key)

    @property
    def name(self) -> str:
        return "pii_rehydrator"

    @property
    def enabled(self) -> bool:
        return getattr(self.config, "enabled", True)

    async def process_request(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        return await self(request, call_next)

    async def __call__(self, request: GatewayRequest, call_next: CallNext) -> GatewayResponse:
        response = await call_next(request)
        if not response or not response.content or not self.redis:
            return response

        prefix = getattr(self.config, "prefix", "gw:pii")
        req_id = getattr(request, "request_id", None) or getattr(request, "id", "default")
        tenant_id = getattr(request, "tenant_id", "") or "default"
        redis_key = f"{prefix}:session:{tenant_id}:{req_id}"

        encrypted_map = await self.redis.get(redis_key)
        if encrypted_map:
            try:
                if isinstance(encrypted_map, str):
                    encrypted_map = encrypted_map.encode()
                mapping_json = self.fernet.decrypt(encrypted_map).decode()
                mapping = json.loads(mapping_json)

                content = response.content
                for placeholder, original_value in mapping.items():
                    content = content.replace(placeholder, original_value)

                response.content = content
            except (InvalidToken, json.JSONDecodeError, Exception) as e:
                logger.error(f"Failed to decrypt or decode PII map: {e}")
            finally:
                await self.redis.delete(redis_key)

        return response
