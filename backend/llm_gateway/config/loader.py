"""
YAML configuration loader with environment variable interpolation.
"""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path
from typing import Any

import yaml

from llm_gateway.config.models import GatewayConfig

logger = logging.getLogger(__name__)

_ENV_VAR_PATTERN = re.compile(r"\$\{([^}]+)\}")


def _interpolate_env(value: Any) -> Any:
    """Replace ``${VAR}`` and ``${VAR:-default}`` in strings."""
    if not isinstance(value, str):
        return value

    def _replace(match: re.Match) -> str:
        expr = match.group(1)
        if ":-" in expr:
            var, default = expr.split(":-", 1)
            return os.environ.get(var.strip(), default.strip())
        return os.environ.get(expr.strip(), match.group(0))

    return _ENV_VAR_PATTERN.sub(_replace, value)


def _walk_and_interpolate(obj: Any) -> Any:
    """Recursively interpolate environment variables in a data structure."""
    if isinstance(obj, dict):
        return {k: _walk_and_interpolate(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_walk_and_interpolate(item) for item in obj]
    return _interpolate_env(obj)


def load_config(path: str | Path | None = None) -> GatewayConfig:
    """Load and validate gateway configuration.

    Resolution order:
    1. Explicit *path* argument.
    2. ``GATEWAY_CONFIG_PATH`` environment variable.
    3. ``llm_gateway/config/gateway_config.yaml`` relative to this file.
    4. Empty (all defaults).

    Args:
        path: Absolute or relative path to a YAML configuration file.

    Returns:
        Validated ``GatewayConfig`` instance.

    Raises:
        FileNotFoundError: When an explicit path does not exist.
        pydantic.ValidationError: When the config fails validation.
    """
    if path is None:
        path = os.environ.get("GATEWAY_CONFIG_PATH")

    if path is None:
        default_path = Path(__file__).parent / "gateway_config.yaml"
        if default_path.exists():
            path = default_path

    if path is not None:
        resolved = Path(path).resolve()
        if not resolved.exists():
            raise FileNotFoundError(f"Config file not found: {resolved}")

        logger.info("Loading gateway config from %s", resolved)
        with open(resolved, encoding="utf-8") as fh:
            raw: dict = yaml.safe_load(fh) or {}

        raw = _walk_and_interpolate(raw)
        return GatewayConfig.model_validate(raw)

    logger.info("No config file found — using defaults")
    return GatewayConfig()
