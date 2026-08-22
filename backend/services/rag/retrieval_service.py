# """RAG Retrieval and Search Service Module.

# This module provides synchronous vector similarity search against a Qdrant collection 
# and an asynchronous batch retrieval tool for querying multiple prompts in parallel.
# """

# import asyncio
# from typing import Any, List, Optional
# from qdrant_client.http.exceptions import ResponseHandlingException, UnexpectedResponse

# from core.config import setup
# from services.rag.embedding_service import embed_text



# def rag_search(
#     query_text: str,
#     limit: int = 2,
#     collection_name: str = "RAG_Search",
#     client: Optional[Any] = None,
# ) -> str:
#     """Retrieves relevant text context from a Qdrant vector database using dense embedding search.

#     Args:
#         query_text (str): Search query string.
#         limit (int, optional): Maximum number of results to retrieve. Defaults to 2.
#         collection_name (str, optional): Target vector collection name. Defaults to "rag_collection".
#         client (QdrantClient, optional): Active Qdrant client connection. If None, 
#             `setup(collection_name)` is invoked.

#     Returns:
#         str: Formatted user query and retrieved context string, or an error message if retrieval fails.

#     Raises:
#         ValueError: If `query_text` is invalid or empty.
#     """
#     if not isinstance(query_text, str) or not query_text.strip():
#         return "User query - None\n\nContext - No query text provided."

#     if limit <= 0:
#         return f"User query - {query_text}\n\nContext - Invalid limit parameter specified (must be > 0)."

#     # 1. Initialize DB connection if client is not supplied
#     if client is None:
#         try:
#             client, _ = setup(collection_name=collection_name)
#         except Exception as err:
#             return f"User query - {query_text}\n\nContext - Database connection error: {err}"

#     # 2. Generate vector embedding for the query
#     try:
#         query_vector = embed_text(query_text)
#     except Exception as err:
#         return f"User query - {query_text}\n\nContext - Failed to generate query embedding: {err}"

#     # 3. Query Qdrant collection using the generated vector
#     try:
#         dense_results = client.query_points(
#             collection_name=collection_name,
#             query=query_vector,
#             limit=limit,
#             with_payload=True,
#         )
#     except UnexpectedResponse as err:
#         return f"User query - {query_text}\n\nContext - Database error ({err.status_code}): {err.reason_phrase}"
#     except ResponseHandlingException as err:
#         return f"User query - {query_text}\n\nContext - Network error when reaching vector database."
#     except Exception as err:
#         return f"User query - {query_text}\n\nContext - Search failure: {err}"

#     # 4. Process retrieved points
#     if not dense_results.points:
#         return f"User query - {query_text}\n\nContext - No matching results found."

#     context_parts: List[str] = []
#     chunk_index = 1

#     for point in dense_results.points:
#         payload = point.payload or {}
#         # Extract text from metadata payload dictionary
#         chunk_text = payload.get("metadata", {}).get("text") or payload.get("text", "")

#         if chunk_text:
#             context_parts.append(f"{chunk_index}. {chunk_text}")
#             chunk_index += 1

#     if not context_parts:
#         return f"User query - {query_text}\n\nContext - Points retrieved but no text content found in payload."

#     context = "\n\n".join(context_parts)
#     return f"User query - {query_text}\n\nContext -\n{context}"


# async def retrieval_tool(queries: List[str], collection_name: str = "RAG_Search") -> str:
#     """Asynchronously executes multiple RAG search queries in parallel using asyncio.

#     Args:
#         queries (List[str]): List of query strings to search.
#         collection_name (str, optional): Target vector database collection. Defaults to "rag_collection".

#     Returns:
#         str: Concatenated text string containing the formatted results for all queries.

#     Raises:
#         ValueError: If `queries` is not a valid list.
#     """
#     if not isinstance(queries, list):
#         raise ValueError("Input 'queries' must be a list of strings.")

#     if not queries:
#         return "No queries provided to retrieval tool."

#     # Non-blocking execution of synchronous CPU/I-O search calls via asyncio threads
#     loop = asyncio.get_running_loop()
    
#     try:
#         # Pre-establish connection client once to reuse across parallel searches
#         client, _ = setup(collection_name=collection_name)
#     except Exception as err:
#         return f"Error initializing database connection for batch search: {err}"

#     tasks = [
#         loop.run_in_executor(None, rag_search, query, 3, collection_name, client)
#         for query in queries
#     ]

#     results = await asyncio.gather(*tasks, return_exceptions=True)

#     formatted_results = []
#     for index, res in enumerate(results):
#         if isinstance(res, Exception):
#             formatted_results.append(
#                 f"User query - {queries[index]}\n\nContext - Search task encountered error: {res}"
#             )
#         else:
#             formatted_results.append(str(res))

#     return "\n\n" + ("=" * 40) + "\n\n".join(formatted_results)

from __future__ import annotations

import asyncio
from typing import Any, Optional

from qdrant_client.http.exceptions import (
    ResponseHandlingException,
    UnexpectedResponse,
)

from core.config import setup
from services.rag.embedding_service import embed_text


def rag_search(
    query_text: str,
    limit: int = 3,
    collection_name: str = "RAG_Search",
    client: Optional[Any] = None,
) -> str:
    if not isinstance(query_text, str) or not query_text.strip():
        return "User query - None\n\nContext - No query text provided."

    if limit <= 0:
        return (
            f"User query - {query_text}\n\n"
            "Context - Invalid limit parameter specified."
        )

    if client is None:
        try:
            client, _ = setup(collection_name=collection_name)
        except Exception as err:
            return (
                f"User query - {query_text}\n\n"
                f"Context - Database connection error: {err}"
            )

    try:
        query_vector = embed_text(query_text)
    except Exception as err:
        return (
            f"User query - {query_text}\n\n"
            f"Context - Failed to generate query embedding: {err}"
        )

    try:
        dense_results = client.query_points(
            collection_name=collection_name,
            query=query_vector,
            limit=limit,
            with_payload=True,
        )
    except UnexpectedResponse as err:
        return (
            f"User query - {query_text}\n\n"
            f"Context - Database error "
            f"({err.status_code}): {err.reason_phrase}"
        )
    except ResponseHandlingException:
        return (
            f"User query - {query_text}\n\n"
            "Context - Network error when reaching vector database."
        )
    except Exception as err:
        return (
            f"User query - {query_text}\n\n"
            f"Context - Search failure: {err}"
        )

    if not dense_results.points:
        return (
            f"User query - {query_text}\n\n"
            "Context - No matching results found."
        )

    context_parts: list[str] = []

    for index, point in enumerate(dense_results.points, start=1):
        payload = point.payload or {}

        metadata = payload.get("metadata") or {}

        chunk_text = (
            metadata.get("text")
            or payload.get("text")
            or ""
        )

        if chunk_text:
            context_parts.append(
                f"{index}. {chunk_text}"
            )

    if not context_parts:
        return (
            f"User query - {query_text}\n\n"
            "Context - Points retrieved but no text content found."
        )

    context = "\n\n".join(context_parts)

    return (
        f"User query - {query_text}\n\n"
        f"Context -\n{context}"
    )


async def retrieval_tool(
    queries: list[str],
    collection_name: str = "RAG_Search",
) -> list[str]:
    if not isinstance(queries, list):
        raise ValueError("queries must be a list of strings")

    if not queries:
        return []

    try:
        client, _ = setup(
            collection_name=collection_name
        )
    except Exception as err:
        return [
            (
                f"User query - {query}\n\n"
                f"Context - Database initialization failed: {err}"
            )
            for query in queries
        ]

    loop = asyncio.get_running_loop()

    tasks = [
        loop.run_in_executor(
            None,
            rag_search,
            query,
            3,
            collection_name,
            client,
        )
        for query in queries
    ]

    results = await asyncio.gather(
        *tasks,
        return_exceptions=True,
    )

    formatted_results: list[str] = []

    for index, result in enumerate(results):
        if isinstance(result, Exception):
            formatted_results.append(
                f"User query - {queries[index]}\n\n"
                f"Context - Search task failed: {result}"
            )
        else:
            formatted_results.append(str(result))

    return formatted_results