from bson import ObjectId
from core.config import apikey_collection
from fastapi import HTTPException, status

def delete_api_key(api_key_id: str):
    try:
        target_id = ObjectId(api_key_id)

        api_key_exits = apikey_collection.find_one({
            "_id": target_id
        })

        if api_key_exits is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="api key not found"
            )
        
        apikey_collection.delete_one(
            {
                "_id": target_id
            }
        )

        return "API key deleted sucessfully"

    except Exception as e:
        return f"Unable to delete the api key - {e}"
    