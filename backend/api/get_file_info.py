from fastapi import status, HTTPException, APIRouter
from services.document.file_metadata import get_file_info

file_info_router = APIRouter(
    prefix="/api/V1",
    tags=["File_Info"]
)

@file_info_router.get("/file_metadata/{user_id}?")
def get_file_info(user_id: str):
    try:
        result = get_file_info(user_id)

        if result == "user id is must":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="user id is must"
            )
        
        if result == "user does not exists":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="user not found"
            )
        
        return result

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected Error occured. {e}"
        )