from core.config import apikey_collection
import time

REQUEST = 30

def verify_api_key(api_key: str, user_id: str):
    try:
        get_user_api_key = apikey_collection.find_one(
            {
                "user_id": user_id,
                "api_key": api_key
            }
        )

        if not get_user_api_key:
            return "Invalid API KEY"
        
        if get_user_api_key["usage"] > REQUEST:
            return "Exceeded the rate limit for free user plan"
        
        curr = time.time()
        curr = time.ctime(curr)
        
        # if get_user_api_key["expire_at"] > curr:
        #     return "Your API KEY expired. Try create new one"
        
        return "API KEY verified valid key"
        
    except Exception as e:
        return f"Error verifying API key: {str(e)}"