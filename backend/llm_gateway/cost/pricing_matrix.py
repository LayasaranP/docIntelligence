from __future__ import annotations

import threading
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timezone

from llm_gateway.config.models import PricingConfig, PricingEntry


class PricingMatrix:
    """In-memory pricing matrix indexed by (provider, model)."""

    def __init__(self, config: PricingConfig | None = None):
        self._lock = threading.Lock()
        self._matrix: Dict[Tuple[str, str], List[PricingEntry]] = {}
        if config is not None:
            self.reload(config.entries)

    def reload(self, entries: List[PricingEntry]) -> None:
        """Hot-reload pricing entries."""
        new_matrix: Dict[Tuple[str, str], List[PricingEntry]] = {}
        for entry in entries:
            key = (entry.provider.lower(), entry.model.lower())
            if key not in new_matrix:
                new_matrix[key] = []
            new_matrix[key].append(entry)

        # Sort by effective_from descending (treating None as datetime.min)
        for key in new_matrix:
            new_matrix[key].sort(
                key=lambda x: x.effective_from if x.effective_from is not None else datetime.min.replace(tzinfo=timezone.utc if x.effective_from and x.effective_from.tzinfo else None),
                reverse=True,
            )

        with self._lock:
            self._matrix = new_matrix

    def get_price(self, provider: str, model: str, as_of: Optional[datetime] = None) -> Optional[PricingEntry]:
        """Gets the effective price for a provider/model at a given time."""
        if as_of is None:
            as_of = datetime.now(timezone.utc)

        key = (provider.lower(), model.lower())

        with self._lock:
            entries = list(self._matrix.get(key, []))

        for entry in entries:
            eff_from = entry.effective_from
            if eff_from is None:
                return entry
            # Align timezones if needed
            if eff_from.tzinfo is None and as_of.tzinfo is not None:
                eff_from = eff_from.replace(tzinfo=timezone.utc)
            elif eff_from.tzinfo is not None and as_of.tzinfo is None:
                as_of = as_of.replace(tzinfo=timezone.utc)

            if eff_from <= as_of:
                if entry.effective_to is not None:
                    eff_to = entry.effective_to
                    if eff_to.tzinfo is None and as_of.tzinfo is not None:
                        eff_to = eff_to.replace(tzinfo=timezone.utc)
                    if as_of > eff_to:
                        continue
                return entry

        return None
