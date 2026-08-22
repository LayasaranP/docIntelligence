from pathlib import Path

from services.document.parser_service import extract_text_from_pdf
from services.rag.chunking_service import chunking
from services.rag.embedding_service import embed_text
from services.rag.vectordb_service import store_chunks


def validate_config(
    pdf_path: str,
    collection_name: str,
    batch_size: int,
    filename_base: str,
) -> Path:
    """Validate user-provided configuration."""

    if not pdf_path or not str(pdf_path).strip():
        raise ValueError("PDF path is required.")

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    if not path.is_file():
        raise ValueError(f"PDF path is not a file: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("The uploaded file must be a PDF.")

    if not collection_name or not collection_name.strip():
        raise ValueError("Collection name is required.")

    if not filename_base or not filename_base.strip():
        raise ValueError("Filename base is required.")

    if not isinstance(batch_size, int):
        raise TypeError("Batch size must be an integer.")

    if batch_size <= 0:
        raise ValueError("Batch size must be greater than 0.")

    return path


def ingest_pdf(
    pdf_path: str,
    collection_name: str,
    batch_size: int,
    filename_base: str,
) -> dict:
    """
    Extract, chunk, embed, and store a user-provided PDF.
    """

    # ------------------------------------------------------------------
    # 1. Validate user configuration
    # ------------------------------------------------------------------

    path = validate_config(
        pdf_path=pdf_path,
        collection_name=collection_name,
        batch_size=batch_size,
        filename_base=filename_base,
    )

    # ------------------------------------------------------------------
    # 2. Extract PDF text
    # ------------------------------------------------------------------

    try:
        print("Extracting text from PDF...")

        text, doc = extract_text_from_pdf(str(path))

        if not text or not text.strip():
            raise ValueError("No text could be extracted from the PDF.")

        if doc is None:
            raise ValueError(
                "PDF parser did not return a document object."
            )

        print(
            f"PDF extraction successful "
            f"({len(text)} characters)."
        )

    except Exception as exc:
        raise RuntimeError(
            f"Failed to extract PDF: {exc}"
        ) from exc

    # ------------------------------------------------------------------
    # 3. Create chunks
    # ------------------------------------------------------------------

    try:
        print("Creating document chunks...")

        chunks, image_chunks = chunking(
            text,
            doc,
            filename_base=filename_base,
        )

        chunks = list(chunks or [])
        image_chunks = list(image_chunks or [])

        if not chunks:
            raise ValueError(
                "No text chunks were created from the PDF."
            )

        print(
            f"Created {len(chunks)} text chunks "
            f"and {len(image_chunks)} image chunks."
        )

    except Exception as exc:
        raise RuntimeError(
            f"Failed to chunk document: {exc}"
        ) from exc

    # ------------------------------------------------------------------
    # 4. Generate embeddings
    # ------------------------------------------------------------------

    doc_chunks = []
    failed_chunks = 0

    print("Generating embeddings...")

    for index, chunk in enumerate(chunks):
        try:
            if not isinstance(chunk, dict):
                raise TypeError(
                    "Chunk must be a dictionary."
                )

            chunk_id = chunk.get("id")
            content = chunk.get("content")
            metadata = chunk.get("metadata", {})

            if not chunk_id:
                raise ValueError(
                    "Chunk is missing an ID."
                )

            if not isinstance(content, str) or not content.strip():
                raise ValueError(
                    f"Chunk {chunk_id} has empty content."
                )

            embedding = embed_text(content)

            if embedding is None:
                raise ValueError(
                    f"Embedding returned None for chunk {chunk_id}."
                )

            if not isinstance(embedding, (list, tuple)):
                raise TypeError(
                    f"Invalid embedding type for chunk {chunk_id}."
                )

            if len(embedding) == 0:
                raise ValueError(
                    f"Empty embedding returned for chunk {chunk_id}."
                )

            doc_chunks.append(
                {
                    "id": chunk_id,
                    "content": embedding,
                    "metadata": metadata,
                }
            )

        except Exception as exc:
            failed_chunks += 1

            print(
                f"Warning: Failed to process chunk "
                f"{index + 1}: {exc}"
            )

    if not doc_chunks:
        raise RuntimeError(
            "No chunks were successfully embedded."
        )

    print(
        f"Successfully embedded "
        f"{len(doc_chunks)}/{len(chunks)} chunks."
    )

    # ------------------------------------------------------------------
    # 5. Store in vector database
    # ------------------------------------------------------------------

    try:
        print(
            f"Storing chunks in collection "
            f"'{collection_name}'..."
        )

        store_result = store_chunks(
            chunks=doc_chunks,
            collection_name=collection_name,
            batch_size=batch_size,
        )

    except Exception as exc:
        raise RuntimeError(
            f"Failed to store chunks in vector database: {exc}"
        ) from exc

    # ------------------------------------------------------------------
    # 6. Return result
    # ------------------------------------------------------------------

    return {
        "success": True,
        "chunks_found": len(chunks),
        "chunks_embedded": len(doc_chunks),
        "chunks_failed": failed_chunks,
        "image_chunks": len(image_chunks),
        "store_result": store_result,
    }