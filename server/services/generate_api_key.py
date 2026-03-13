import secrets
from core.config import hash_password, apikey_collection
import time

def generate_api_key(apikey_name: str, user_id: str = "default_user_id", expire_at: int = 3600) -> dict:
    """Generates a secure random API key."""
    generated_api_key = secrets.token_urlsafe(32)
    hashed_key = hash_password(generated_api_key)

    apikey_collection.insert_one(
        {
            "user_id": user_id, 
            "apikey_name": apikey_name,
            "api_key": hashed_key,
            "usage": 0,
            "last_used": time.strftime("%Y-%m-%d %H:%M:%S"),
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "expire_at": expire_at
        }
    )

    return {
            "user_id": user_id, 
            "apikey_name": apikey_name,
            "api_key": generated_api_key,
            "usage": 0,
            "last_used": time.strftime("%Y-%m-%d %H:%M:%S"),
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "expire_at": expire_at
        }
