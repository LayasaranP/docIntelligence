from core.config import apikey_collection

def get_all_keys(user_id: str, limit: int, skip: int):
    
    keys_cursor = apikey_collection.find({"user_id": user_id}).skip(skip) \
                                   .limit(limit)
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

        user_keys_list.append(keys)
            
    return user_keys_list
