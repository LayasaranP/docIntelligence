from fastapi import APIRouter, HTTPException, status
from core.schema import LoginSchema
from services.auth.login_service import login_user 

verify_user_router = APIRouter()

@verify_user_router.post("/login")
async def login(login_data: LoginSchema):
    result = login_user(login_data)
    
    if result["message"] == "User not found, check your email and try again":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found, check your email and try again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if result["message"] == "Invalid password, please try again":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password, please try again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if "Error occurred" in result["message"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )
        
    return result