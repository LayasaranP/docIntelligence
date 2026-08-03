from fastapi import UploadFile, File, APIRouter, HTTPException, status
from core.logging_config import doc_intelligence_logger as logger
from services.document.upload_docs_s3 import upload_file_to_s3
from services.rag_ingestion_pipeline import RAGIngestionPipeline
from services.document.file_metadata import update_file_info
import uuid

document_router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    responses={404: {"description": "Not found"}}
)

MAX_FILE_SIZE = 15 * 1024 * 1024  


@document_router.post("/uploads", status_code=status.HTTP_201_CREATED)
async def upload_file(file: UploadFile = File(...)):
    if not file:
        raise HTTPException(status_code=422, detail="No file provided")

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    try:
        contents = await file.read()
        file_size = len(contents)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Maximum {MAX_FILE_SIZE // (1024**2)} MB"
            )

        await file.seek(0)

        document_id = str(uuid.uuid4())
        object_name = f"dev/raw/{document_id}/{file.filename}"

        upload_success = upload_file_to_s3(
            file_obj=file.file, 
            object_name=object_name
        )

        if not upload_success:
            raise HTTPException(status_code=500, detail="S3 upload failed")
        
        object_url = f"s3://doc-intelligence-us-east-1/dev/raw/{document_id}/{file.filename}"
        
        rag_pipeline = RAGIngestionPipeline(object_url)
        rag_pipeline.run()

        update_file_info(file.filename, file_size, document_id, file.content_type)

        return {
            "document_id": document_id,
            "filename": file.filename,
            "content_type": file.content_type,
            "size": file_size
        }

    except HTTPException:
        raise 
    except Exception as e:
        # logger.exception("Unexpected error during file upload")
        raise HTTPException(status_code=500, detail="Upload failed")
    finally:
        await file.close()
