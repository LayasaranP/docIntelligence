from __future__ import annotations

import asyncio
import random
from typing import Any, AsyncIterator

from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncGroq,
    RateLimitError,
)
from groq.types.chat import ChatCompletion


class GroqProvider:
    """
    Async Groq API provider with:

        - Async/non-blocking API calls
        - Configurable timeout
        - Configurable retries
        - Exponential backoff with jitter
        - Rate-limit handling
        - Connection/timeout/transient error handling
        - JSON or normal text completions
        - Streaming responses
    """

    DEFAULT_MODEL = "qwen/qwen3.6-27b"
    DEFAULT_TEMPERATURE = 0.6
    DEFAULT_TOP_P = 0.95
    DEFAULT_MAX_TOKENS = 100

    RETRYABLE_STATUS_CODES = {
        408,  # Request Timeout
        409,  # Conflict
        429,  # Too Many Requests
        500,
        502,
        503,
        504,
    }

    def __init__(
        self,
        api_key: str,
        model: str = DEFAULT_MODEL,
        timeout: float = 60.0,
        max_retries: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 30.0,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("api_key must not be empty")

        if not model or not model.strip():
            raise ValueError("model must not be empty")

        if timeout <= 0:
            raise ValueError("timeout must be greater than 0")

        if max_retries < 0:
            raise ValueError("max_retries must be >= 0")

        if base_delay < 0:
            raise ValueError("base_delay must be >= 0")

        if max_delay < base_delay:
            raise ValueError(
                "max_delay must be >= base_delay"
            )

        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay

        # Provider manages retries itself.
        self.client = AsyncGroq(
            api_key=api_key,
            timeout=timeout,
            max_retries=0,
        )

    # ------------------------------------------------------------------
    # VALIDATION
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_completion_params(
        max_tokens: int,
        temperature: float,
    ) -> None:
        if max_tokens <= 0:
            raise ValueError(
                "max_tokens must be greater than 0"
            )

        if not 0 <= temperature <= 2:
            raise ValueError(
                "temperature must be between 0 and 2"
            )

    @staticmethod
    def _validate_prompts(
        user_prompt: str,
        system_prompt: str,
    ) -> None:
        if not user_prompt or not user_prompt.strip():
            raise ValueError(
                "user_prompt must not be empty"
            )

        if not system_prompt or not system_prompt.strip():
            raise ValueError(
                "system_prompt must not be empty"
            )

    # ------------------------------------------------------------------
    # RETRY HANDLING
    # ------------------------------------------------------------------

    @staticmethod
    def _get_retry_after(
        exc: RateLimitError,
    ) -> float | None:
        try:
            response = getattr(
                exc,
                "response",
                None,
            )

            if response is None:
                return None

            headers = getattr(
                response,
                "headers",
                None,
            )

            if headers is None:
                return None

            value = headers.get("retry-after")

            if value is None:
                return None

            return max(
                0.0,
                float(value),
            )

        except (TypeError, ValueError):
            return None

    def _backoff_delay(
        self,
        attempt: int,
        retry_after: float | None = None,
    ) -> float:
        if retry_after is not None:
            return min(
                retry_after,
                self.max_delay,
            )

        exponential = self.base_delay * (
            2 ** attempt
        )

        jitter = random.uniform(
            0.75,
            1.25,
        )

        return min(
            exponential * jitter,
            self.max_delay,
        )

    def _is_retryable_error(
        self,
        exc: Exception,
    ) -> bool:
        if isinstance(
            exc,
            (
                APIConnectionError,
                APITimeoutError,
                RateLimitError,
            ),
        ):
            return True

        if isinstance(
            exc,
            APIStatusError,
        ):
            status_code = getattr(
                exc,
                "status_code",
                None,
            )

            return (
                status_code
                in self.RETRYABLE_STATUS_CODES
            )

        # Important:
        # 400-level validation errors such as
        # json_validate_failed are NOT retried.
        return False

    async def _wait_before_retry(
        self,
        attempt: int,
        exc: Exception,
    ) -> None:
        retry_after = None

        if isinstance(
            exc,
            RateLimitError,
        ):
            retry_after = self._get_retry_after(
                exc
            )

        delay = self._backoff_delay(
            attempt=attempt,
            retry_after=retry_after,
        )

        await asyncio.sleep(delay)

    # ------------------------------------------------------------------
    # COMPLETION
    # ------------------------------------------------------------------

    async def _create_completion(
        self,
        model: str,
        user_prompt: str,
        system_prompt: str,
        max_tokens: int,
        temperature: float,
        response_format: dict[str, Any] | None = None,
    ) -> ChatCompletion:
        """
        Create a completion.

        response_format:
            None
                -> normal text response

            {"type": "json_object"}
                -> JSON object response
        """

        messages = [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ]

        for attempt in range(
            self.max_retries + 1
        ):
            try:
                request_kwargs: dict[str, Any] = {
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_completion_tokens": max_tokens,
                    "top_p": self.DEFAULT_TOP_P,
                    "reasoning_effort": "none",
                    "reasoning_format": "hidden",
                    "stream": False,
                }

                # IMPORTANT:
                # Only enable JSON mode when explicitly requested.
                #
                # This allows the same provider to support:
                #
                # Orchestrator       -> JSON
                # Correctness Agent  -> JSON
                # Synthesizer        -> normal text
                #
                if response_format is not None:
                    request_kwargs["response_format"] = (
                        response_format
                    )

                return await (
                    self.client
                    .chat
                    .completions
                    .create(
                        **request_kwargs
                    )
                )

            except Exception as exc:
                if not self._is_retryable_error(
                    exc
                ):
                    raise

                if attempt >= self.max_retries:
                    raise

                await self._wait_before_retry(
                    attempt=attempt,
                    exc=exc,
                )

        raise RuntimeError(
            "Unexpected retry loop termination"
        )

    async def complete(
        self,
        model: str | None,
        user_prompt: str,
        system_prompt: str,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE,
        response_format: dict[str, Any] | None = None,
    ) -> str:
        """
        Generate a non-streaming response.

        By default, the response is normal text.

        For JSON agents:

            response_format={
                "type": "json_object"
            }

        For normal text agents:

            response_format=None
        """

        self._validate_prompts(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
        )

        self._validate_completion_params(
            max_tokens=max_tokens,
            temperature=temperature,
        )

        completion = await self._create_completion(
            model=model or self.model,
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            response_format=response_format,
        )

        if not completion.choices:
            raise RuntimeError(
                "Groq returned no completion choices"
            )

        content = (
            completion
            .choices[0]
            .message
            .content
        )

        if not content:
            raise RuntimeError(
                "Groq returned an empty response"
            )

        return content.strip()

    # ------------------------------------------------------------------
    # STREAMING
    # ------------------------------------------------------------------

    async def stream(
        self,
        user_prompt: str,
        system_prompt: str,
        model: str | None = None,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE,
    ) -> AsyncIterator[str]:
        """
        Stream a normal text response.

        JSON response format is intentionally not used here.
        """

        self._validate_prompts(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
        )

        self._validate_completion_params(
            max_tokens=max_tokens,
            temperature=temperature,
        )

        messages = [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ]

        for attempt in range(
            self.max_retries + 1
        ):
            emitted_content = False

            try:
                completion = await (
                    self.client
                    .chat
                    .completions
                    .create(
                        model=model or self.model,
                        messages=messages,
                        temperature=temperature,
                        max_completion_tokens=max_tokens,
                        top_p=self.DEFAULT_TOP_P,
                        reasoning_effort="none",
                        reasoning_format="hidden",
                        stream=True,
                    )
                )

                async for chunk in completion:
                    if not chunk.choices:
                        continue

                    content = (
                        chunk
                        .choices[0]
                        .delta
                        .content
                    )

                    if content:
                        emitted_content = True
                        yield content

                return

            except Exception as exc:
                # Never replay a partially emitted stream.
                if emitted_content:
                    raise

                if not self._is_retryable_error(
                    exc
                ):
                    raise

                if attempt >= self.max_retries:
                    raise

                await self._wait_before_retry(
                    attempt=attempt,
                    exc=exc,
                )

    # ------------------------------------------------------------------
    # RESOURCE MANAGEMENT
    # ------------------------------------------------------------------

    async def close(self) -> None:
        await self.client.close()

    async def __aenter__(
        self,
    ) -> "GroqProvider":
        return self

    async def __aexit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:
        await self.close()