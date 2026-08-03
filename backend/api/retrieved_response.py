from fastapi import APIRouter, HTTPException, status, Security
from fastapi.security import APIKeyHeader
from rag.retriever.retrieval_graph import get_response
from services.users.verify_api_key import verify_api_key
from core.config import apikey_collection, conversation_collection
import time

retriever_router = APIRouter(
    prefix="/api/V1",
    tags=["RAG"]
)

api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=True)

@retriever_router.post("/retriver/documents")
async def get_response_llm(prompt: str, user_id: str, apiKey: str = Security(api_key_header)):

    get_verification = verify_api_key(apiKey, user_id)

    if get_verification == "Invalid API KEY":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API KEY"
        )
    
    if get_verification == "Exceeded the rate limit for free user plan":
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded for Free Plan."
        )

    if get_verification == "Your API KEY expired. Try create new one":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Your API key has expired. Please generate a new one."
        )
    
    apikey_collection.update_one(
        {'user_id': user_id, "api_key": apiKey}, 
        { 
            '$inc': {'usage': 1},
            '$set': {"last_used": time.strftime("%Y-%m-%d %H:%M:%S")}
        }
    )

    try:
        res = await get_response(prompt)
        conversation_collection.insert_one(
            {
                "user_id": user_id,
                "prompt": prompt,
                "answer": res,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }
        )
        return res
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while processing your request. {e}"
        )
    