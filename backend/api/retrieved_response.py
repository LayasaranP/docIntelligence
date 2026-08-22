from __future__ import annotations

from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    HTTPException,
    Security,
    status,
)
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from core.config import (
    apikey_collection,
    conversation_collection,
)
from services.chat_service.chat_service import answer_user_query
from services.users.verify_api_key import verify_api_key


retriever_router = APIRouter(
    prefix="/api/V1",
    tags=["RAG"],
)

api_key_header = APIKeyHeader(
    name="X-API-KEY",
    auto_error=True,
)


# ------------------------------------------------------------------
# REQUEST SCHEMA
# ------------------------------------------------------------------

class RAGRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=10_000,
        description="User's RAG query.",
    )
    user_id: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="User identifier.",
    )


# ------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------

def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


async def update_api_usage(
    user_id: str,
    api_key: str,
) -> None:
    """
    Update API usage without blocking the FastAPI event loop.

    This assumes apikey_collection is a synchronous PyMongo collection.
    """

    timestamp = utc_now()

    await run_in_threadpool(
        apikey_collection.update_one,
        {
            "user_id": user_id,
            "api_key": api_key,
        },
        {
            "$inc": {
                "usage": 1,
            },
            "$set": {
                "last_used": timestamp,
            },
        },
    )


async def save_conversation(
    user_id: str,
    prompt: str,
    answer: str,
) -> None:
    """
    Persist conversation without blocking the event loop.

    Logging failure is intentionally handled separately from the
    successful LLM response.
    """

    await run_in_threadpool(
        conversation_collection.insert_one,
        {
            "user_id": user_id,
            "prompt": prompt,
            "answer": answer,
            "timestamp": utc_now(),
        },
    )


# ------------------------------------------------------------------
# API ENDPOINT
# ------------------------------------------------------------------

@retriever_router.post(
    "/retriver/documents",
    status_code=status.HTTP_200_OK,
)
async def get_response_llm(
    request: RAGRequest,
    api_key: str = Security(api_key_header),
):
    """
    Execute the complete RAG pipeline.

    Flow:

        API Key verification
            ->
        Usage update
            ->
        Orchestrator
            ->
        Sub-query generation
            ->
        Parallel retrieval
            ->
        Correctness assessment
            ->
        Final natural-language answer
            ->
        Conversation persistence
    """

    prompt = request.prompt.strip()
    user_id = request.user_id.strip()

    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Prompt must not be empty.",
        )

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="user_id must not be empty.",
        )

    # --------------------------------------------------------------
    # 1. VERIFY API KEY
    # --------------------------------------------------------------

    try:
        verification_result = await run_in_threadpool(
            verify_api_key,
            api_key,
            user_id,
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to verify API key.",
        )

    if verification_result == "Invalid API KEY":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key.",
        )

    if (
        verification_result
        == "Exceeded the rate limit for free user plan"
    ):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded for the Free Plan.",
        )

    if (
        verification_result
        == "Your API KEY expired. Try create new one"
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=(
                "Your API key has expired. "
                "Please generate a new one."
            ),
        )

    # --------------------------------------------------------------
    # 2. UPDATE API USAGE
    # --------------------------------------------------------------

    try:
        await update_api_usage(
            user_id=user_id,
            api_key=api_key,
        )
    except Exception:
        # Do not expose MongoDB errors to the client.
        #
        # Whether this should fail the request depends on your
        # billing/audit requirements. For a normal RAG API,
        # allowing the request to continue is usually preferable.
        pass

    # --------------------------------------------------------------
    # 3. RUN COMPLETE RAG PIPELINE
    # --------------------------------------------------------------

    try:
        answer = await answer_user_query(
            user_query=prompt,
            collection_name="RAG_Search",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="The AI service timed out.",
        ) from None

    except Exception:
        # Do not return raw exception messages in production.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "An error occurred while processing "
                "your request."
            ),
        ) from None

    # --------------------------------------------------------------
    # 4. SAVE CONVERSATION
    # --------------------------------------------------------------

    try:
        await save_conversation(
            user_id=user_id,
            prompt=prompt,
            answer=answer,
        )
    except Exception:
        # Conversation logging failure should not destroy an
        # otherwise successful AI response.
        pass

    # --------------------------------------------------------------
    # 5. RETURN FINAL NATURAL-LANGUAGE ANSWER
    # --------------------------------------------------------------

    return answer