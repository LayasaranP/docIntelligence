"""Qdrant Database Configuration Module.

This module handles client connection and collection setup in a single unified entry point.
"""

import os
from typing import Tuple
from dotenv import load_dotenv

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from qdrant_client.http.exceptions import UnexpectedResponse, ResponseHandlingException

from groq import Groq

load_dotenv()

def setup(
    collection_name: str,
    vector_size: int = 3072,
    distance_metric: Distance = Distance.COSINE
) -> Tuple[QdrantClient, str]:
    """Instantiates a Qdrant client and creates the target collection if it does not exist.

    Args:
        collection_name (str): Name of the target collection.
        vector_size (int, optional): Dimension of vectors to store. Defaults to 3072.
        distance_metric (Distance, optional): Distance metric for similarity search.
            Defaults to Distance.COSINE.

    Returns:
        Tuple[QdrantClient, str]: Active client handle and collection name.

    Raises:
        ValueError: If input validation fails or host environment variables are missing.
        RuntimeError: If connection failure or collection setup error occurs.
    """
    # 1. Input Validation
    if not isinstance(collection_name, str) or not collection_name.strip():
        raise ValueError("Collection name must be a non-empty string.")

    if not isinstance(vector_size, int) or vector_size <= 0:
        raise ValueError("Vector size must be a positive integer.")

    # 2. Environment Credentials Handling
    qdrant_host = os.environ.get("qdrant_host")
    qdrant_api_key = os.environ.get("qdrant_api_key") or os.environ.get("qrant_api_key")

    if not qdrant_host:
        raise ValueError(
            "Qdrant host URL missing. Please set 'qdrant_host' in your environment or .env file."
        )

    # 3. Client Initialization & Collection Setup
    try:
        client = QdrantClient(
            url=qdrant_host,
            api_key=qdrant_api_key,
            timeout=10.0
        )

        # Check and create collection if missing
        if not client.collection_exists(collection_name=collection_name):
            client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(size=vector_size, distance=distance_metric),
            )

        return client, collection_name

    except UnexpectedResponse as err:
        raise RuntimeError(f"Qdrant API error ({err.status_code}): {err.reason_phrase}") from err

    except ResponseHandlingException as err:
        raise RuntimeError(f"Network connection failed when reaching Qdrant host: {err}") from err

    except Exception as err:
        raise RuntimeError(f"Failed to setup Qdrant collection '{collection_name}': {err}") from err


qwen_model = os.environ.get("QWEN_MODEL")
llama_model = os.environ.get("LLAMA_70B_MODEL")
groq_client = Groq(api_key=os.getenv("groq_api_key"))