from core.schema import LoginSchema
from core.config import check_password, user_collection, create_jwt_token
import os
from dotenv import load_dotenv

load_dotenv()
secret_key = os.getenv("SECRET_KEY")

def login_user(login_data: LoginSchema):
    """This function handles user login by validating the provided credentials."""
    try:
        user = user_collection.find_one({"email": login_data.email})
        
        if not user:
            return {
                "message": "User not found, check your email and try again"
            }
        
        password_check_result = check_password(login_data.password, user["password"])
        
        if password_check_result == "Password is incorrect":
            return {
                "message": "Invalid password, please try again"
            }
        
        token_data = {
            "user_id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "pricing_plan": user.get("pricing_plan", "current plan")
        }

        # token = create_jwt_token(token_data, secret_key)
        
        return {
            "message": "Login successful",
            "token": token_data
        }

    except Exception as e:
        return {
            "message": f"Error occurred during user login: {str(e)}"
        }