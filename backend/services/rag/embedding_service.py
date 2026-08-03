"""Gemini Embedding Service Module.

This module provides utility functions for generating vector embeddings 
from text and image inputs using Google's Gemini Embedding API with 
automatic retry handling for rate limits and transient errors.
"""

import mimetypes
import os
import time
from typing import List, Optional
from dotenv import load_dotenv

from google import genai
from google.genai import types
from google.genai.errors import APIError

load_dotenv()

# Initialize Client using configured API key or default environment variable
GEMINI_API_KEY = os.environ.get("gemini_embedding_api_key")
if not GEMINI_API_KEY:
    raise ValueError(
        "API Key for Gemini Embedding service not found. "
        "Please set 'gemini_embedding_api_key' in your environment or .env file."
    )

gemini_client = genai.Client(api_key=GEMINI_API_KEY)


def _call_with_retry(
    api_func, 
    max_retries: int = 5, 
    initial_delay: float = 1.0, 
    backoff_factor: float = 2.0
):
    """Helper function to execute API calls with exponential backoff for rate limits.

    Args:
        api_func (callable): Function wrapping the Gemini API call.
        max_retries (int): Maximum number of retry attempts.
        initial_delay (float): Initial wait time in seconds.
        backoff_factor (float): Multiplier for delay on each retry.

    Returns:
        The response object from the API function.

    Raises:
        APIError: If retries are exhausted or a non-retryable error occurs.
    """
    delay = initial_delay
    for attempt in range(max_retries + 1):
        try:
            return api_func()
        except APIError as err:
            # Check for Rate Limit / Quota Exceeded (429) or Server Errors (5xx)
            is_rate_limit = getattr(err, "code", None) == 429 or "RESOURCE_EXHAUSTED" in str(err)
            is_server_error = getattr(err, "code", None) and 500 <= err.code < 600

            if (is_rate_limit or is_server_error) and attempt < max_retries:
                time.sleep(delay)
                delay *= backoff_factor
            else:
                raise err


def embed_text(
    text: str,
    model: str = "gemini-embedding-2",
    task_type: str = "SEMANTIC_SIMILARITY",
    max_retries: int = 5,
) -> List[float]:
    """Generates a vector embedding for a given text string.

    Args:
        text (str): The raw text content to embed.
        model (str, optional): The Gemini embedding model identifier. 
            Defaults to "text-embedding-004".
        task_type (str, optional): The target task type for optimization 
            (e.g., 'SEMANTIC_SIMILARITY', 'RETRIEVAL_DOCUMENT'). 
            Defaults to "SEMANTIC_SIMILARITY".
        max_retries (int, optional): Number of times to retry on 429 rate limits.
            Defaults to 5.

    Returns:
        List[float]: A list of floating-point values representing the vector embedding.

    Raises:
        ValueError: If `text` is empty or not a valid string.
        RuntimeError: If an error occurs during API communication or embedding parsing.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input 'text' must be a non-empty string.")

    try:
        config = types.EmbedContentConfig(task_type=task_type)
        
        response = _call_with_retry(
            lambda: gemini_client.models.embed_content(
                model=model,
                config=config,
                contents=text,
            ),
            max_retries=max_retries,
        )

        if not response.embeddings or not response.embeddings[0].values:
            raise RuntimeError("Gemini API returned an empty embedding response.")

        return list(response.embeddings[0].values)

    except APIError as err:
        if getattr(err, "code", None) == 429 or "RESOURCE_EXHAUSTED" in str(err):
            raise RuntimeError("Gemini API rate limit/quota exceeded after retries.") from err
        raise RuntimeError(f"Gemini API error ({getattr(err, 'code', 'Unknown')}): {err}") from err
    except Exception as err:
        raise RuntimeError(f"Failed to generate text embedding: {err}") from err


def embed_image(
    image_path: str,
    model: str = "text-embedding-004",
    mime_type: Optional[str] = None,
    max_retries: int = 5,
) -> List[float]:
    """Reads a local image file and generates its multimodal vector embedding.

    Args:
        image_path (str): File system path to the target image file.
        model (str, optional): The Gemini multimodal embedding model identifier. 
            Defaults to "text-embedding-004".
        mime_type (str, optional): Explicit MIME type of the image (e.g., "image/jpeg", "image/png").
            If None, it will be automatically inferred from the file extension.
        max_retries (int, optional): Number of times to retry on 429 rate limits.
            Defaults to 5.

    Returns:
        List[float]: A list of floating-point values representing the image vector embedding.

    Raises:
        FileNotFoundError: If `image_path` does not exist on disk.
        ValueError: If file path parameters are invalid or MIME type cannot be determined.
        RuntimeError: If reading the file or generating embeddings fails.
    """
    if not isinstance(image_path, str) or not image_path.strip():
        raise ValueError("A valid file path string must be provided for 'image_path'.")

    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"Target image file does not exist: {image_path}")

    resolved_mime_type = mime_type or mimetypes.guess_type(image_path)[0] or "image/jpeg"

    try:
        with open(image_path, "rb") as image_file:
            image_bytes = image_file.read()

        response = _call_with_retry(
            lambda: gemini_client.models.embed_content(
                model=model,
                contents=[
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=resolved_mime_type,
                    )
                ],
            ),
            max_retries=max_retries,
        )

        if not response.embeddings or not response.embeddings[0].values:
            raise RuntimeError("Gemini API returned an empty embedding response for the image.")

        return list(response.embeddings[0].values)

    except APIError as err:
        if getattr(err, "code", None) == 429 or "RESOURCE_EXHAUSTED" in str(err):
            raise RuntimeError("Gemini API rate limit/quota exceeded after retries.") from err
        raise RuntimeError(f"Gemini API error ({getattr(err, 'code', 'Unknown')}): {err}") from err
    except OSError as err:
        raise OSError(f"Failed to read image file at '{image_path}': {err}") from err
    except Exception as err:
        raise RuntimeError(f"Failed to generate image embedding for '{image_path}': {err}") from err