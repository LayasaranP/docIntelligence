from __future__ import annotations

import os
import tempfile
import uuid

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    status,
)

from services.document.upload_docs_s3 import upload_file_to_s3
from services.rag.ingestion_service import ingest_pdf
from services.document.file_metadata import update_file_info


document_router = APIRouter(
    prefix="/documents",
    tags=["documents"],
    responses={
        404: {
            "description": "Not found"
        }
    },
)


MAX_FILE_SIZE = 15 * 1024 * 1024  # 15 MB
S3_BUCKET = "doc-intelligence-us-east-1"
S3_ENVIRONMENT = "dev"
COLLECTION_NAME = "RAG_Search"


@document_router.post(
    "/uploads",
    status_code=status.HTTP_201_CREATED,
)
async def upload_file(
    file: UploadFile = File(...),
):
    """
    Upload a PDF document and ingest it into the RAG collection.

    Flow:

        PDF Upload
            ->
        Validate file
            ->
        Upload to S3
            ->
        Run PDF ingestion
            ->
        Update file metadata
            ->
        Return result
    """

    # --------------------------------------------------------------
    # 1. VALIDATE FILE
    # --------------------------------------------------------------

    if not file:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No file provided.",
        )

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required.",
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are allowed.",
        )

    # --------------------------------------------------------------
    # 2. READ AND VALIDATE SIZE
    # --------------------------------------------------------------

    try:
        contents = await file.read()

        file_size = len(contents)

        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=(
                    f"File too large. Maximum allowed size is "
                    f"{MAX_FILE_SIZE // (1024 * 1024)} MB."
                ),
            )

        # Reset UploadFile stream.
        await file.seek(0)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to read uploaded file.",
        ) from None

    # --------------------------------------------------------------
    # 3. GENERATE DOCUMENT ID
    # --------------------------------------------------------------

    document_id = str(uuid.uuid4())

    # Prevent unsafe path issues from user-supplied filenames.
    safe_filename = os.path.basename(file.filename)

    object_name = (
        f"{S3_ENVIRONMENT}/raw/"
        f"{document_id}/"
        f"{safe_filename}"
    )

    object_url = (
        f"s3://{S3_BUCKET}/"
        f"{object_name}"
    )

    # --------------------------------------------------------------
    # 4. TEMPORARY LOCAL FILE
    # --------------------------------------------------------------

    temp_file_path = None

    try:
        # ----------------------------------------------------------
        # 5. UPLOAD TO S3
        # ----------------------------------------------------------

        upload_success = upload_file_to_s3(
            file_obj=file.file,
            object_name=object_name,
        )

        if not upload_success:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to upload file to storage.",
            )

        # ----------------------------------------------------------
        # 6. CREATE TEMPORARY PDF
        # ----------------------------------------------------------

        # ingest_pdf() expects a local PDF path.
        # Therefore, write the uploaded bytes to a temporary file.

        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False,
        ) as temp_file:

            temp_file.write(contents)

            temp_file_path = temp_file.name

        # ----------------------------------------------------------
        # 7. INGEST PDF
        # ----------------------------------------------------------

        ingestion_result = ingest_pdf(
            pdf_path=temp_file_path,
            collection_name=COLLECTION_NAME,
            batch_size=10,
            filename_base=os.path.splitext(
                safe_filename
            )[0],
        )

        # ----------------------------------------------------------
        # 8. SAVE FILE METADATA
        # ----------------------------------------------------------

        update_file_info(
            safe_filename,
            file_size,
            document_id,
            file.content_type,
        )

        # ----------------------------------------------------------
        # 9. RETURN RESPONSE
        # ----------------------------------------------------------

        return {
            "document_id": document_id,
            "filename": safe_filename,
            "content_type": file.content_type,
            "size": file_size,
            "collection_name": COLLECTION_NAME,
            "s3_object": object_url,
            "ingestion": ingestion_result,
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload or ingestion failed.",
        ) from None

    finally:
        # ----------------------------------------------------------
        # 10. CLEAN TEMPORARY FILE
        # ----------------------------------------------------------

        if temp_file_path:
            try:
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
            except OSError:
                pass

        await file.close()