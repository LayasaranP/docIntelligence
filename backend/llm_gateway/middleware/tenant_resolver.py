"""
Tenant resolution middleware.

Resolves tenant context from the authenticated API key and populates
``GatewayRequest.tenant_id`` and ``GatewayRequest.org_id``.
"""

from __future__ import annotations

import logging

from llm_gateway.config.models import GatewayConfig
from llm_gateway.middleware.base import (
    CallNext,
    GatewayRequest,
    GatewayResponse,
)

logger = logging.getLogger(__name__)


class TenantResolverMiddleware:
    """Resolves tenant context from the gateway configuration.

    After authentication has populated ``api_key_id`` / ``tenant_id``,
    this middleware validates the tenant exists in configuration and
    attaches any tenant-specific metadata.
    """

    def __init__(self, config: GatewayConfig, *, enabled: bool = True) -> None:
        self._config = config
        self._enabled = enabled

    @property
    def name(self) -> str:
        return "tenant_resolver"

    @property
    def enabled(self) -> bool:
        return self._enabled

    async def process_request(
        self,
        request: GatewayRequest,
        call_next: CallNext,
    ) -> GatewayResponse:
        tenant_id = request.tenant_id

        if tenant_id and tenant_id in self._config.tenants:
            tenant = self._config.tenants[tenant_id]
            # Enrich org_id if available from tenant config.
            if tenant.org_id and not request.org_id:
                request.org_id = tenant.org_id
            request.metadata["tenant_resolved"] = True
            logger.debug("Resolved tenant %s (org: %s)", tenant_id, request.org_id)
        else:
            request.metadata["tenant_resolved"] = False
            if tenant_id:
                logger.debug(
                    "Tenant %s not found in config — using global defaults",
                    tenant_id,
                )

        return await call_next(request)
