from fastapi import APIRouter, HTTPException, status, Security
from fastapi.security import APIKeyHeader
from rag.retriever.retrieval_graph import get_response
from core.config import apikey_collection, check_password

retriever_router = APIRouter(
    prefix="/api/V1",
    tags=["RAG"]
)

api_key_header = APIKeyHeader(name="X-API-KEY", auto_error=True)

@retriever_router.post("/retriver/documents")
async def get_response_llm(prompt: str, user_id: str, apiKey: str = Security(api_key_header)):
    try:
        keys_cursor = apikey_collection.find({"user_id": user_id})
        user_keys_list = []

        for key in keys_cursor:
            keys = {
               "key_id": str(key["_id"]),
               "user_id": key["user_id"],
               "api_key_name": key["apikey_name"],
               "api_key": key["api_key"],
               "usage": key["usage"],
                "last_used": key["last_used"],
               "created_at": key["created_at"]
            }

        correct_key = ""

        user_keys_list.append(keys)

        for i in user_keys_list:
            if check_password(apiKey, i["api_key"]):
                correct_key = "correct"
            else:
                correct_key = "not correct"
        
        if correct_key == "not correct":
            raise HTTPException (
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API KEY"
            )

        res = await get_response(prompt)
        return res
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error. {e}"
        )