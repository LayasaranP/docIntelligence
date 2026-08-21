from __future__ import annotations

import asyncio
import random
from typing import AsyncIterator

from google import genai
from google.genai import errors, types


class GoogleGenAIProvider:
    """
    Async Google Gen AI API provider with configurable retries
    and exponential backoff.

    Features:
        - Async/non-blocking API calls.
        - Configurable request timeout.
        - Configurable retry count.
        - Exponential backoff with jitter.
        - Special handling for rate limits.
        - Handles connection, timeout, and transient API errors.
        - Supports both complete and streaming responses.
        - Does not retry a stream after content has been emitted.

    Args:
        api_key: Google Gemini API key.
        model: Gemini model identifier.
        timeout: Request timeout in seconds.
        max_retries: Maximum number of retries after the initial request.
        base_delay: Initial retry delay in seconds.
        max_delay: Maximum delay between retries.
    """

    DEFAULT_MODEL = "gemini-2.5-flash"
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
        """
        Initialize the async Google Gen AI provider.

        Args:
            api_key: API key for the Gemini Developer API.
            model: Gemini model identifier.
            timeout: Maximum duration of an individual API request.
            max_retries: Number of retries after the first failed attempt.
            base_delay: Initial exponential backoff delay.
            max_delay: Maximum delay between retries.

        Raises:
            ValueError: If configuration values are invalid.
        """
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
            raise ValueError("max_delay must be >= base_delay")

        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay

        # Disable SDK-level retries so this provider owns retry behavior.
        #
        # HttpRetryOptions(attempts=1) means:
        #     1 total attempt, 0 SDK-level retries.
        #
        # The google-genai SDK otherwise has built-in retry behavior for
        # transient HTTP failures.
        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=int(timeout * 1000),
                retry_options=types.HttpRetryOptions(
                    attempts=1,
                ),
            ),
        ).aio

    @staticmethod
    def _validate_completion_params(
        max_tokens: int,
        temperature: float,
        top_p: float,
    ) -> None:
        """
        Validate generation parameters.

        Args:
            max_tokens: Maximum number of output tokens.
            temperature: Sampling temperature.
            top_p: Nucleus sampling parameter.

        Raises:
            ValueError: If parameters are outside valid ranges.
        """
        if max_tokens <= 0:
            raise ValueError("max_tokens must be greater than 0")

        if not 0 <= temperature <= 2:
            raise ValueError("temperature must be between 0 and 2")

        if not 0 < top_p <= 1:
            raise ValueError("top_p must be greater than 0 and <= 1")

    @staticmethod
    def _validate_prompts(
        user_prompt: str,
        system_prompt: str,
    ) -> None:
        """
        Validate input prompts.

        Args:
            user_prompt: User prompt.
            system_prompt: System instructions.

        Raises:
            ValueError: If either prompt is empty.
        """
        if not user_prompt or not user_prompt.strip():
            raise ValueError("user_prompt must not be empty")

        if not system_prompt or not system_prompt.strip():
            raise ValueError("system_prompt must not be empty")

    @staticmethod
    def _get_retry_after(exc: Exception) -> float | None:
        """
        Extract the server-provided retry delay from a rate-limit error.

        Google Gen AI API errors expose the HTTP response through the
        exception's response attribute in current SDK versions.

        Returns:
            Retry delay in seconds, or None if unavailable.
        """
        try:
            response = getattr(exc, "response", None)

            if response is None:
                return None

            headers = getattr(response, "headers", None)

            if headers is None:
                return None

            value = headers.get("retry-after")

            if value is None:
                return None

            return max(0.0, float(value))

        except (TypeError, ValueError):
            return None

    def _backoff_delay(
        self,
        attempt: int,
        retry_after: float | None = None,
    ) -> float:
        """
        Calculate exponential backoff with jitter.

        Args:
            attempt: Zero-based retry attempt.
            retry_after: Server-provided retry delay.

        Returns:
            Delay in seconds.
        """
        if retry_after is not None:
            return min(retry_after, self.max_delay)

        exponential = self.base_delay * (2**attempt)

        # +/-25% jitter to reduce synchronized retries.
        jitter = random.uniform(0.75, 1.25)

        return min(exponential * jitter, self.max_delay)

    @staticmethod
    def _get_status_code(exc: Exception) -> int | None:
        """
        Extract the HTTP status code from a Google Gen AI SDK error.
        """
        return getattr(exc, "code", None)

    def _is_retryable_error(self, exc: Exception) -> bool:
        """
        Determine whether an exception should be retried.

        Google Gen AI maps HTTP 4xx responses to ClientError and
        5xx responses to ServerError, both deriving from APIError.

        Returns:
            True when the error is considered transient.
        """
        if not isinstance(exc, errors.APIError):
            # Preserve support for underlying network exceptions if they
            # are surfaced directly by the transport layer.
            exc_name = type(exc).__name__

            return exc_name in {
                "TimeoutException",
                "ConnectError",
                "ReadTimeout",
                "ConnectTimeout",
            }

        status_code = self._get_status_code(exc)

        return status_code in self.RETRYABLE_STATUS_CODES

    async def _wait_before_retry(
        self,
        attempt: int,
        exc: Exception,
    ) -> None:
        """
        Wait asynchronously before retrying a failed request.

        Args:
            attempt: Zero-based retry attempt.
            exc: Exception that caused the retry.
        """
        retry_after = (
            self._get_retry_after(exc)
            if self._get_status_code(exc) == 429
            else None
        )

        delay = self._backoff_delay(
            attempt=attempt,
            retry_after=retry_after,
        )

        await asyncio.sleep(delay)

    def _build_config(
        self,
        system_prompt: str,
        max_tokens: int,
        temperature: float,
        top_p: float,
    ) -> types.GenerateContentConfig:
        """
        Build the Gemini generation configuration.
        """
        return types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=temperature,
            top_p=top_p,
            max_output_tokens=max_tokens,
        )

    async def _create_completion(
        self,
        user_prompt: str,
        system_prompt: str,
        max_tokens: int,
        temperature: float,
        top_p: float,
    ):
        """
        Execute a non-streaming completion with async retries.

        Returns:
            Google Gen AI GenerateContentResponse.

        Raises:
            Exception: The final API/transport exception after retries.
        """
        config = self._build_config(
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

        for attempt in range(self.max_retries + 1):
            try:
                return await self.client.models.generate_content(
                    model=self.model,
                    contents=user_prompt,
                    config=config,
                )

            except Exception as exc:
                # Do not retry errors that are not transient.
                if not self._is_retryable_error(exc):
                    raise

                # Nothing left to retry.
                if attempt >= self.max_retries:
                    raise

                await self._wait_before_retry(
                    attempt=attempt,
                    exc=exc,
                )

        raise RuntimeError("Unexpected retry loop termination")

    async def complete(
        self,
        user_prompt: str,
        system_prompt: str,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE,
        top_p: float = DEFAULT_TOP_P,
    ) -> str:
        """
        Generate a complete response asynchronously.

        Args:
            user_prompt: User prompt.
            system_prompt: System instructions.
            max_tokens: Maximum completion tokens.
            temperature: Sampling temperature from 0 to 2.
            top_p: Nucleus sampling parameter.

        Returns:
            Complete generated response.

        Raises:
            ValueError: For invalid input parameters.
            errors.APIError: For Google API errors.
            RuntimeError: If Google returns no usable content.
        """
        self._validate_prompts(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
        )

        self._validate_completion_params(
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

        completion = await self._create_completion(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

        content = getattr(completion, "text", None)

        if not content:
            raise RuntimeError("Google Gen AI returned an empty response")

        return content

    async def stream(
        self,
        user_prompt: str,
        system_prompt: str,
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temperature: float = DEFAULT_TEMPERATURE,
        top_p: float = DEFAULT_TOP_P,
    ) -> AsyncIterator[str]:
        """
        Stream a response asynchronously.

        Retries are only performed if the stream fails before any
        content has been emitted. Once content has been emitted,
        the request is not replayed because doing so could duplicate
        output.

        Args:
            user_prompt: User prompt.
            system_prompt: System instructions.
            max_tokens: Maximum completion tokens.
            temperature: Sampling temperature from 0 to 2.
            top_p: Nucleus sampling parameter.

        Yields:
            Text chunks as they are received.

        Raises:
            ValueError: For invalid input parameters.
            errors.APIError: For Google API errors.
        """
        self._validate_prompts(
            user_prompt=user_prompt,
            system_prompt=system_prompt,
        )

        self._validate_completion_params(
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

        config = self._build_config(
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
        )

        for attempt in range(self.max_retries + 1):
            emitted_content = False

            try:
                completion_stream = (
                    await self.client.models.generate_content_stream(
                        model=self.model,
                        contents=user_prompt,
                        config=config,
                    )
                )

                async for chunk in completion_stream:
                    content = getattr(chunk, "text", None)

                    if content:
                        emitted_content = True
                        yield content

                return

            except Exception as exc:
                # Never replay a partially emitted stream.
                if emitted_content:
                    raise

                if not self._is_retryable_error(exc):
                    raise

                if attempt >= self.max_retries:
                    raise

                await self._wait_before_retry(
                    attempt=attempt,
                    exc=exc,
                )

    async def close(self) -> None:
        """
        Close the underlying async client.

        Call this when the provider is no longer needed.
        """
        await self.client.aclose()

    async def __aenter__(self) -> "GoogleGenAIProvider":
        """
        Enter async context manager.
        """
        return self

    async def __aexit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:
        """
        Close the provider when leaving the context manager.
        """
        await self.close()