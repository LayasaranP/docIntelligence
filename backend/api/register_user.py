from fastapi import APIRouter, HTTPException, status
from core.schema import RegisterSchema
from services.auth.signup_service import register_user 

register_user_router = APIRouter()

@register_user_router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_data: RegisterSchema):

    result = register_user(user_data)
    
    if result.get("message") == "Username already exists":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Username already exists"
        )
    
    if "Error occurred" in result.get("message", ""):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=result["message"]
        )
        
    return result