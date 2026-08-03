from fastapi import APIRouter, HTTPException, status
from core.logging_config import doc_intelligence_logger as logger
from services.document.get_upload_docs import download_s3_file_locally

get_document_router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    responses={404: {"description": "Not found"}}
)


@get_document_router.get("/process/{document_id}")
async def process_doc(document_id: str):

    s3_key = f"dev/raw/{document_id}/document.pdf"
    local_target = f"./temp/{document_id}.pdf"
    
    success = download_s3_file_locally(s3_key, local_target)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Could not retrieve document from storage."
        )
    
    return {"message": "File ready for local processing", "path": local_target}