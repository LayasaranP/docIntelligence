from __future__ import annotations

from typing import Protocol, Dict, Optional
import functools

class TokenizerAdapter(Protocol):
    def count_tokens(self, text: str) -> int:
        ...

class TiktokenAdapter:
    """Uses tiktoken to count tokens. Lazy loads tiktoken to reduce startup time."""
    def __init__(self, model_name: str):
        self.model_name = model_name
        self._encoding = None

    def _get_encoding(self):
        if self._encoding is None:
            import tiktoken
            try:
                self._encoding = tiktoken.encoding_for_model(self.model_name)
            except KeyError:
                self._encoding = tiktoken.get_encoding("cl100k_base")
        return self._encoding

    def count_tokens(self, text: str) -> int:
        if not text:
            return 0
        encoding = self._get_encoding()
        return len(encoding.encode(text))

class CharEstimatorAdapter:
    """Estimates tokens based on character count (chars / 4)."""
    def count_tokens(self, text: str) -> int:
        if not text:
            return 0
        return max(1, len(text) // 4)

@functools.lru_cache(maxsize=128)
def get_tokenizer(provider: str, model: str) -> TokenizerAdapter:
    """Factory function to get a tokenizer adapter based on provider and model."""
    if provider.lower() in ("openai", "azure"):
        try:
            import tiktoken
            return TiktokenAdapter(model)
        except ImportError:
            return CharEstimatorAdapter()
    return CharEstimatorAdapter()
