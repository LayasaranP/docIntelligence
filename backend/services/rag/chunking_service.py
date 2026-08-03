"""PDF Chunking and Content Extraction Module.

This module provides services for processing pre-extracted text from PDF files 
into structured text chunks based on Table of Contents (TOC) hierarchy, alongside 
metadata-enriched references to extracted images.
"""

from datetime import datetime, timezone
import os
from typing import Any, Dict, List, Optional, Tuple
import uuid


def generate_table_of_contents(doc: Any) -> List[Dict[str, Any]]:
    """Generates a structured Table of Contents from an open PyMuPDF document.

    Args:
        doc (fitz.Document): An open PyMuPDF Document instance.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing TOC entries with keys:
            - "section" (str): Heading tag level ('h1', 'h2', 'h3', 'h4', etc.).
            - "title" (str): Lowercased and whitespace-stripped section title.
            - "page_number" (int): Page number where the section starts.

    Raises:
        AttributeError: If `doc` lacks a valid PyMuPDF `.get_toc()` method.
    """
    if not hasattr(doc, "get_toc"):
        raise AttributeError("The provided object is not a valid PyMuPDF Document instance.")

    toc: List[Dict[str, Any]] = []

    try:
        raw_toc = doc.get_toc() or []
        for element in raw_toc:
            # PyMuPDF TOC elements follow the pattern: [lvl, title, page, ...]
            if not isinstance(element, (list, tuple)) or len(element) < 3:
                continue

            level, title, page_number = element[0], element[1], element[2]
            heading_tag = f"h{level}" if isinstance(level, int) and 1 <= level <= 6 else "h3"

            toc.append({
                "section": heading_tag,
                "title": title.strip().lower() if isinstance(title, str) else "",
                "page_number": page_number,
            })
    except Exception as err:
        raise RuntimeError(f"Failed to generate Table of Contents from document: {err}") from err

    return toc


def chunking(
    raw_text: str,
    doc: Any,
    filename_base: str = "pdf_file",
    image_folder_path: Optional[str] = "extracted_images"
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Chunks provided raw PDF text based on TOC sections and collects extracted image metadata.

    Args:
        raw_text (str): The raw text previously extracted from the PDF document.
        doc (fitz.Document): An open PyMuPDF Document instance used to retrieve the TOC.
        filename_base (str, optional): The original PDF filename for tracking metadata. 
            Defaults to "pdf_file".
        image_folder_path (str, optional): Path to the directory where images have been extracted.
            Defaults to "extracted_images".

    Returns:
        Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]: A tuple containing two lists:
            - `chunks`: List of text chunk dictionaries with UUIDs and metadata.
            - `image_chunks`: List of image asset dictionaries with UUIDs and metadata.

    Raises:
        ValueError: If `raw_text` is invalid.
        RuntimeError: If unexpected failures occur during processing.
    """
    if not isinstance(raw_text, str):
        raise ValueError("A valid text string must be provided for raw_text.")

    source_id = str(uuid.uuid4())
    chunks: List[Dict[str, Any]] = []
    image_chunks: List[Dict[str, Any]] = []

    # 1. Generate Table of Contents from document instance
    try:
        toc = generate_table_of_contents(doc)
    except Exception as err:
        raise RuntimeError(f"Error generating TOC during chunking process: {err}") from err

    # 2. Process existing extracted image files into metadata chunks
    if image_folder_path and os.path.exists(image_folder_path) and os.path.isdir(image_folder_path):
        for img_filename in os.listdir(image_folder_path):
            full_file_path = os.path.join(image_folder_path, img_filename)

            if not os.path.isfile(full_file_path):
                continue

            # Safely parse page number from standard naming: page_{X}_img_{Y}.ext
            page_number: Optional[int] = None
            try:
                parts = img_filename.split("_")
                if len(parts) >= 2 and parts[0] == "page":
                    page_number = int(parts[1])
            except (ValueError, IndexError):
                page_number = None

            image_metadata = {
                "source_id": source_id,
                "chunk_id": str(uuid.uuid4()),
                "filename": filename_base,
                "file_type": "pdf",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "page_number": page_number,
                "content_type": "image",
                "file_path": full_file_path,
            }

            image_chunks.append({
                "id": str(uuid.uuid4()),
                "content": full_file_path,
                "metadata": image_metadata,
            })

    # 3. Locate TOC section indices within the provided raw text
    indexes: List[Dict[str, Any]] = []
    for item in toc:
        title = item.get("title", "")
        if not title:
            continue

        index = raw_text.find(title)
        if index != -1:
            indexes.append({
                "title": title,
                "index": index,
                "level": item.get("section"),
                "page": item.get("page_number"),
            })

    # Sort section markers chronologically by their character index in text
    indexes.sort(key=lambda x: x["index"])

    # 4. Handle initial preface/introductory text prior to the first TOC section heading
    if indexes and indexes[0]["index"] > 0:
        initial_text = raw_text[:indexes[0]["index"]]
        if initial_text.strip():
            chunks.append({
                "id": str(uuid.uuid4()),
                "content": initial_text,
                "metadata": {
                    "source_id": source_id,
                    "chunk_id": str(uuid.uuid4()),
                    "filename": filename_base,
                    "file_type": "pdf",
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "title": "Introduction",
                    "level": "h0",
                    "page": 1,
                    "length": len(initial_text),
                    "text": initial_text,
                },
            })

    # 5. Build chunks for identified sections
    for i, section in enumerate(indexes):
        start_index = section["index"]
        end_index = indexes[i + 1]["index"] if (i + 1) < len(indexes) else len(raw_text)
        chunk_text = raw_text[start_index:end_index]

        chunks.append({
            "id": str(uuid.uuid4()),
            "content": chunk_text,
            "metadata": {
                "source_id": source_id,
                "chunk_id": str(uuid.uuid4()),
                "filename": filename_base,
                "file_type": "pdf",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "title": section["title"],
                "level": section["level"],
                "page": section["page"],
                "length": len(chunk_text),
                "text": chunk_text,
            },
        })

    return chunks, image_chunks