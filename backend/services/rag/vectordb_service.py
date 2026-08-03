"""Qdrant Chunk Vector Storage Service.

This module provides utility functions for batching and storing text or image
vector embeddings with associated metadata into a Qdrant vector database collection.
"""

from typing import Any, Dict, List
import uuid

from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse
from qdrant_client.models import PointStruct

from core.config import setup



def store_chunks(
    chunks: List[Dict[str, Any]],
    collection_name: str,
    batch_size: int = 100,
    client: Any = None,
) -> str:
    """Stores a list of chunk dictionaries with embeddings and metadata in Qdrant.

    Args:
        chunks (List[Dict[str, Any]]): A list of dictionaries representing chunks. Each chunk
            must contain:
            - 'id' (str or int or UUID): Unique point identifier.
            - 'embedding' or 'vector' (List[float]): Floating-point vector array.
            - 'metadata' (Dict[str, Any]): Dictionary of payload attributes.
        collection_name (str): Target Qdrant collection name.
        batch_size (int, optional): Number of points to upsert per batch. Defaults to 100.
        client (QdrantClient, optional): Optional active Qdrant client instance. If None,
            `setup(collection_name)` will be called to initialize connection.

    Returns:
        str: Success message stating the total count of stored chunks.

    Raises:
        ValueError: If `chunks` input is invalid, empty, or points contain invalid UUIDs/vectors.
        RuntimeError: If vector storage or upsert operations fail on Qdrant server.
    """
    if not isinstance(chunks, list):
        raise ValueError("Input 'chunks' must be a list of chunk dictionaries.")

    if not chunks:
        return "✓ Stored 0 chunks"

    if not isinstance(collection_name, str) or not collection_name.strip():
        raise ValueError("A valid non-empty collection_name string must be provided.")

    # 1. Reuse existing client or establish connection via setup
    if client is None:
        try:
            client, _ = setup(collection_name)
        except Exception as err:
            raise RuntimeError(f"Failed to initialize Qdrant setup for collection '{collection_name}': {err}") from err

    # 2. Build and validate Qdrant PointStruct objects
    points: List[PointStruct] = []

    for index, chunk in enumerate(chunks):
        if not isinstance(chunk, dict):
            raise ValueError(f"Chunk at index {index} is not a valid dictionary.")

        chunk_id = chunk.get("id")
        # Support either 'embedding' or 'vector' key
        vector = chunk.get("content")
        metadata = chunk.get("metadata", {})

        # Validation checks
        if chunk_id is None:
            raise ValueError(f"Chunk at index {index} is missing an 'id'.")

        # Cast string UUIDs if applicable
        if isinstance(chunk_id, str):
            try:
                # Ensure valid UUID string or let Qdrant handle string IDs
                chunk_id = str(uuid.UUID(chunk_id))
            except ValueError:
                pass  # Keep as custom string if not standard UUID format

        if not isinstance(vector, list) or not vector or not all(isinstance(v, (int, float)) for v in vector):
            raise ValueError(
                f"Chunk ID '{chunk_id}' at index {index} contains an invalid vector array. "
                f"Ensure 'vector' or 'embedding' is populated with float values rather than raw text."
            )

        point = PointStruct(
            id=chunk_id,
            vector=vector,
            payload=metadata if isinstance(metadata, dict) else {"content": str(metadata)},
        )
        points.append(point)

    # 3. Upsert points in batches to prevent memory/payload overload
    total_points = len(points)
    try:
        for i in range(0, total_points, batch_size):
            batch = points[i : i + batch_size]
            client.upsert(
                collection_name=collection_name,
                points=batch,
                wait=True,  # Blocks until write is confirmed
            )

        return f"✓ Stored {total_points} chunks"

    except UnexpectedResponse as err:
        raise RuntimeError(f"Qdrant API error during chunk upsert ({err.status_code}): {err.reason_phrase}") from err

    except ResponseHandlingException as err:
        raise RuntimeError(f"Network error when writing chunks to collection '{collection_name}': {err}") from err

    except Exception as err:
        raise RuntimeError(f"Failed to store chunks in collection '{collection_name}': {err}") from err