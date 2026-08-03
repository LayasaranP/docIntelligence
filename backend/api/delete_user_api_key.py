from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from services.users.delete_api_key import delete_api_key

delete_api_key_router = APIRouter(
    prefix="/api/v1/api-keys",
    tags=["API Keys"]
)

@delete_api_key_router.delete("/delete/{api_key_id}")
def delete_key(api_key_id: str):
    try:
        delete_api_key(api_key_id)

        return JSONResponse(
            content={"message": "API key deleted successfully"},
            status_code=status.HTTP_200_OK
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred while deleting the key."
        )