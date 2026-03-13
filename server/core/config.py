# Database configuration and password hashing utilities
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

uri = os.getenv("MONGODB_URI")
if not uri:
    raise ValueError("MONGODB_URI not found in environment variables")

client = MongoClient(uri)

db = client["mydatabase"]
user_collection = db["users"]
conversation_collection = db["conversations"]
usage_collection = db["usage"]
analysis_collection = db["analysis"]
apikey_collection = db["api_keys"]


# Password hashing and verification functions
import bcrypt

salt = bcrypt.gensalt()

def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())

def check_password(password, hashed):
    try:
        if not bcrypt.checkpw(password.encode(), hashed):
            return "Password is incorrect"
    except Exception:
        return "Password is incorrect"
    
    return "Password is correct"


# jwt token generation and verification

import jwt
def create_jwt_token(data, secret_key, algorithm="HS256"):
    """Generates a JWT token with the given data."""
    try:
        token = jwt.encode(data, secret_key, algorithm=algorithm)
        return token
    except Exception as e:
        return f"Error creating JWT token: {str(e)}"
    
def verify_jwt_token(token, secret_key, algorithms=["HS256"]):
    """Verifies a JWT token and returns the decoded data."""
    try:
        decoded_data = jwt.decode(token, secret_key, algorithms=algorithms)
        return decoded_data
    
    except jwt.ExpiredSignatureError:
        return "Token has expired"
    except jwt.InvalidTokenError:
        return "Invalid token"
    except Exception as e:
        return f"Error verifying JWT token: {str(e)}"
    