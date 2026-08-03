"""Qdrant Database Configuration Module.

This module handles client connection, collection initialization, and status
checking for vector search operations using Qdrant.
"""

import os
from typing import Tuple
from dotenv import load_dotenv

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from qdrant_client.http.exceptions import UnexpectedResponse, ResponseHandlingException

load_dotenv()


def get_qdrant_client() -> QdrantClient:
    """Instantiates and returns a QdrantClient using environment credentials.

    Returns:
        QdrantClient: Connected Qdrant database client instance.

    Raises:
        ValueError: If host environment variables are missing.
        RuntimeError: If connecting to the Qdrant instance fails.
    """
    qdrant_host = os.environ.get("qdrant_host")
    # Fixed typo in env variable key ('qdrant_api_key' instead of 'qrant_api_key')
    qdrant_api_key = os.environ.get("qdrant_api_key") or os.environ.get("qrant_api_key")

    if not qdrant_host:
        raise ValueError(
            "Qdrant host URL missing. Please set 'qdrant_host' in your environment or .env file."
        )

    try:
        client = QdrantClient(
            url=qdrant_host,
            api_key=qdrant_api_key,
            timeout=10.0  # Set connection timeout
        )
        return client
    except Exception as err:
        raise RuntimeError(f"Failed to instantiate Qdrant Client: {err}") from err


def setup(
    collection_name: str,
    vector_size: int = 3072,
    distance_metric: Distance = Distance.COSINE
) -> Tuple[QdrantClient, str]:
    """Initializes Qdrant client and creates a collection if it does not exist.

    Args:
        collection_name (str): Name of the target collection.
        vector_size (int, optional): Dimension of vectors to store. Defaults to 3072 
            (e.g., Gemini / OpenAI embeddings).
        distance_metric (Distance, optional): Distance metric for similarity search. 
            Defaults to Distance.COSINE.

    Returns:
        Tuple[QdrantClient, str]: Active client handle and collection name.

    Raises:
        ValueError: If inputs are invalid or environment settings are missing.
        RuntimeError: If API/network errors or collection creation failures occur.
    """
    if not isinstance(collection_name, str) or not collection_name.strip():
        raise ValueError("Collection name must be a non-empty string.")

    if not isinstance(vector_size, int) or vector_size <= 0:
        raise ValueError("Vector size must be a positive integer.")

    client = get_qdrant_client()

    try:
        # Check collection existence directly using Qdrant's built-in helper method
        exists = client.collection_exists(collection_name=collection_name)

        if not exists:
            client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=vector_size, distance=distance_metric),
            )
            return f"Collection '{collection_name}' successfully created."
        else:
            return f"Collection '{collection_name}' already exists."

        return client, collection_name

    except UnexpectedResponse as err:
        raise RuntimeError(f"Qdrant API error ({err.status_code}): {err.reason_phrase}") from err

    except ResponseHandlingException as err:
        raise RuntimeError(f"Network connection failed when reaching Qdrant host: {err}") from err

    except Exception as err:
        raise RuntimeError(f"Failed to setup Qdrant collection '{collection_name}': {err}") from err