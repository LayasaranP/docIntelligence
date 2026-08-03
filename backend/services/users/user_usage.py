from core.config import usage_collection

def update_user_usage(user_id: str, token_usage: int, no_of_uploaded_docs: int, total_conversation: int, number_of_request: int):
    try:
        if not user_id or not token_usage or not no_of_uploaded_docs or not token_usage or not total_conversation or not number_of_request:
            return "Credentials are must"

        usage_collection.insert_one({
            "user_id": user_id,
            "token_usage": token_usage,
            "no_of_uploaded_docs": no_of_uploaded_docs,
            "total_conversation": total_conversation,
            "number_of_request": number_of_request
        })

        return "Inserted Successfully"

    except Exception as e:
        print(f"Unexpected Error occured. {e}")
