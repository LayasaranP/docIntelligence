from core.config import check_password, apikey_collection

def verify_api_key(api_key: str):
    try:
        apikey_doc = apikey_collection.find_one({"api_key": api_key})
        if not apikey_doc:
            return "Invalid API key"
            
        return check_password(api_key, apikey_doc["apikey_name"])
        
    except Exception as e:
        return f"Error verifying API key: {str(e)}"