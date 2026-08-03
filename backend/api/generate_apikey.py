from fastapi import APIRouter, status, HTTPException
from pydantic import BaseModel
from typing import Optional
from services.users.generate_api_key import generate_api_key
from core.config import apikey_collection

class APIKeyRequest(BaseModel):
    api_name: str
    user_id: str
    expire_at: Optional[str] = None

generate_api_key_router = APIRouter(
    prefix="/api/V1/api-keys", 
    tags=["API Keys"]
)

@generate_api_key_router.post("/generate", status_code=status.HTTP_201_CREATED)
def create_api_key(payload: APIKeyRequest):
    try:
        api_key_name = payload.api_name
        user_id = payload.user_id

        if not api_key_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="API Key name is must"
            )
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID is must"
            )
        
        existing_key = apikey_collection.find_one({ 
                    "user_id": user_id,
                    "apikey_name": api_key_name
                })

        if existing_key is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="API key name already exists. Give a unique name"
            )
                

        key = generate_api_key(api_key_name, payload.user_id, payload.expire_at)

        return key
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error {e}"
        )

