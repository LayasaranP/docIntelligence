from fastapi import APIRouter, status, HTTPException
from services.users.get_user_api_keys import get_all_keys
from typing import List

get_keys_router = APIRouter(
    prefix="/api/V1/api-keys", 
    tags=["API Keys"]
)

@get_keys_router.get("/keys/{user_id}")
def get_user_keys_db(user_id: str, limit: int, skip: int) -> List:
    try:
        keys_data_DB = get_all_keys(user_id, limit, skip)
        print(keys_data_DB)
        return keys_data_DB
    
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unable to get your keys. {e}"
        )
    