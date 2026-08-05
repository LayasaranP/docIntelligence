"""PDF Chunking and Content Extraction Module.

This module provides services for processing pre-extracted text from PDF files
into structured text chunks based on Table of Contents (TOC) hierarchy, alongside
metadata-enriched references to extracted images.
"""

from datetime import datetime, timezone
import os
import re
from typing import Any, Dict, List, Optional, Tuple
import uuid


_PUNCTUATION_TO_STRIP = " \t\r\n\"'“”‘’,.:;!?()[]{}<>|"


def generate_table_of_contents(doc: Any) -> List[Dict[str, Any]]:
    """Generates a structured Table of Contents from an open PyMuPDF document.

    Args:
        doc (fitz.Document): An open PyMuPDF Document instance.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries containing TOC entries with keys:
            - "section" (str): Heading tag level ('h1', 'h2', 'h3', 'h4', etc.).
            - "title" (str): Lowercased and whitespace-stripped section title.
            - "page_number" (Optional[int]): Page number where the section starts.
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

            try:
                level = int(level)
            except (TypeError, ValueError):
                level = None

            try:
                page_number = int(page_number)
            except (TypeError, ValueError):
                page_number = None

            heading_tag = f"h{level}" if isinstance(level, int) and 1 <= level <= 6 else "h3"

            toc.append(
                {
                    "section": heading_tag,
                    "title": title.strip().lower() if isinstance(title, str) else "",
                    "page_number": page_number,
                }
            )

    except Exception as err:
        raise RuntimeError(f"Failed to generate Table of Contents from document: {err}") from err

    return toc


def _heading_level(section: Optional[str]) -> int:
    """Converts an h-tag like 'h2' to an integer heading level."""
    if not section:
        return 3

    match = re.search(r"(\d+)", str(section))
    if not match:
        return 3

    level = int(match.group(1))
    return level if 1 <= level <= 6 else 3


def _normalize_title(title: str) -> str:
    """Normalizes whitespace in a title."""
    return re.sub(r"\s+", " ", title or "").strip()


def _build_title_regex(title: str) -> Optional[Any]:
    """Builds a flexible regex for matching a TOC title inside extracted text.

    The generated regex:
    - is case-insensitive,
    - allows arbitrary whitespace/newlines between words,
    - allows common punctuation between words,
    - ignores common leading numbering such as '3', '3.1', 'A.'.
    """
    normalized = _normalize_title(title)
    if not normalized:
        return None

    # Remove common leading numbering/bullets from TOC titles.
    # Examples: "3 introduction", "3.1 background", "A. appendix".
    normalized = re.sub(
        r"^(?:\d+(?:\.\d+)*[.)]?|[a-zA-Z][.)])\s+",
        "",
        normalized,
    ).strip()

    if not normalized:
        return None

    cleaned_words: List[str] = []
    for word in normalized.split():
        cleaned_word = word.strip(_PUNCTUATION_TO_STRIP)
        if cleaned_word:
            cleaned_words.append(cleaned_word)

    if not cleaned_words:
        return None

    escaped_words = [re.escape(word) for word in cleaned_words]

    # Allow whitespace/non-breaking spaces or punctuation between title words.
    separator = r"(?:[\s\xA0]+|[ \t]*[,:;.\-–—_/][ \t]*)+"

    pattern = r"(?<!\w)" + separator.join(escaped_words) + r"(?!\w)"
    return re.compile(pattern, re.IGNORECASE | re.DOTALL)


def _find_heading_index(
    text: str,
    title: str,
    start_index: int = 0,
    end_index: Optional[int] = None,
) -> int:
    """Finds the character index of a heading title inside text.

    Returns:
        int: Start character index if found, otherwise -1.
    """
    if not text or not title:
        return -1

    regex = _build_title_regex(title)
    if regex is None:
        return -1

    start_index = max(0, int(start_index or 0))

    if end_index is None:
        end_index = len(text)
    else:
        end_index = min(len(text), int(end_index))

    if start_index >= len(text) or end_index <= start_index:
        return -1

    match = regex.search(text, start_index, end_index)
    return match.start() if match else -1


def _get_page_texts(doc: Any) -> Optional[List[str]]:
    """Extracts text for every page from a PyMuPDF document."""
    if doc is None:
        return None

    try:
        page_count = int(doc.page_count)
    except Exception:
        return None

    page_texts: List[str] = []

    for page_index in range(page_count):
        try:
            if hasattr(doc, "load_page"):
                page = doc.load_page(page_index)
            else:
                page = doc[page_index]

            page_texts.append(page.get_text() or "")
        except Exception:
            return None

    return page_texts


def _build_page_offsets(doc: Any, raw_text: str) -> Optional[List[int]]:
    """Attempts to map each PDF page to a start character offset in raw_text.

    This works when raw_text was built by concatenating page texts directly or
    with a common separator such as '', '\\n', '\\r\\n', '\\n\\n', '\\f', or ' '.

    Returns:
        Optional[List[int]]: Page start offsets if alignment succeeds, else None.
    """
    page_texts = _get_page_texts(doc)
    if page_texts is None:
        return None

    separators = ("", "\n", "\r\n", "\n\n", "\f", " ")

    for sep in separators:
        if sep.join(page_texts) == raw_text:
            offsets: List[int] = []
            cursor = 0
            last_page_index = len(page_texts) - 1

            for page_index, page_text in enumerate(page_texts):
                offsets.append(cursor)
                cursor += len(page_text)

                if page_index < last_page_index:
                    cursor += len(sep)

            return offsets

    return None


def _extract_text_with_page_offsets(doc: Any) -> Tuple[Optional[str], Optional[List[int]]]:
    """Re-extracts full text from doc and returns exact page start offsets."""
    page_texts = _get_page_texts(doc)
    if page_texts is None:
        return None, None

    offsets: List[int] = []
    cursor = 0

    for page_text in page_texts:
        offsets.append(cursor)
        cursor += len(page_text)

    return "".join(page_texts), offsets


def _parse_image_page_number(filename: str) -> Optional[int]:
    """Parses page number from image filenames like page_2_img_1.png."""
    match = re.search(r"page_(\d+)_img_(?:\d+)?", filename, re.IGNORECASE)
    if match:
        return int(match.group(1))

    parts = filename.split("_")
    try:
        if len(parts) >= 2 and parts[0].lower() == "page":
            return int(parts[1])
    except (ValueError, IndexError):
        return None

    return None


def _make_text_chunk(
    source_id: str,
    filename_base: str,
    text: str,
    title: str,
    level: str,
    page: Optional[int],
    section_path: List[str],
    start_index: Optional[int] = None,
    end_index: Optional[int] = None,
) -> Dict[str, Any]:
    """Creates a standardized text chunk."""
    chunk_id = str(uuid.uuid4())

    return {
        "id": chunk_id,
        "content": text,
        "metadata": {
            "source_id": source_id,
            "chunk_id": chunk_id,
            "filename": filename_base,
            "file_type": "pdf",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "title": title,
            "level": level,
            "page": page,
            "length": len(text),
            "text": text,
            "section_path": section_path,
            "start_index": start_index,
            "end_index": end_index,
        },
    }


def chunking(
    raw_text: str,
    doc: Any,
    filename_base: str = "pdf_file",
    image_folder_path: Optional[str] = "extracted_images",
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
        Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]: A tuple containing:
            - chunks: List of text chunk dictionaries with UUIDs and metadata.
            - image_chunks: List of image asset dictionaries with UUIDs and metadata.
    """
    if not isinstance(raw_text, str):
        raise ValueError("A valid text string must be provided for raw_text.")

    source_id = str(uuid.uuid4())
    chunks: List[Dict[str, Any]] = []
    image_chunks: List[Dict[str, Any]] = []

    # 1. Generate Table of Contents from document instance.
    try:
        toc = generate_table_of_contents(doc)
    except Exception as err:
        raise RuntimeError(f"Error generating TOC during chunking process: {err}") from err

    # 2. Process existing extracted image files into metadata chunks.
    if image_folder_path and os.path.exists(image_folder_path) and os.path.isdir(image_folder_path):
        for img_filename in sorted(os.listdir(image_folder_path)):
            full_file_path = os.path.join(image_folder_path, img_filename)

            if not os.path.isfile(full_file_path):
                continue

            page_number = _parse_image_page_number(img_filename)
            image_chunk_id = str(uuid.uuid4())

            image_chunks.append(
                {
                    "id": image_chunk_id,
                    "content": full_file_path,
                    "metadata": {
                        "source_id": source_id,
                        "chunk_id": image_chunk_id,
                        "filename": filename_base,
                        "file_type": "pdf",
                        "created_at": datetime.now(timezone.utc).isoformat(),
                        "page_number": page_number,
                        "content_type": "image",
                        "file_path": full_file_path,
                    },
                }
            )

        image_chunks.sort(
            key=lambda item: (
                item["metadata"].get("page_number") is None,
                item["metadata"].get("page_number") or 0,
            )
        )

    # 3. Align text with PDF pages.
    #
    # If raw_text was generated by concatenating page.get_text() output, we can
    # infer exact page start indexes. If not, re-extract text from doc so the
    # TOC page numbers can still be used reliably.
    working_text = raw_text
    page_offsets = _build_page_offsets(doc, raw_text)

    if page_offsets is None:
        extracted_text, extracted_offsets = _extract_text_with_page_offsets(doc)

        if (
            extracted_text is not None
            and extracted_offsets is not None
            and (extracted_text.strip() or not raw_text.strip())
        ):
            working_text = extracted_text
            page_offsets = extracted_offsets
        else:
            page_offsets = []

    # 4. Locate TOC section indexes within the working text.
    indexes: List[Dict[str, Any]] = []
    heading_stack: List[Tuple[int, str]] = []
    last_found_index = -1

    for item in toc:
        title = _normalize_title(item.get("title", ""))
        section_tag = item.get("section", "h3")
        level = _heading_level(section_tag)
        page_number = item.get("page_number")

        # Maintain hierarchy for section_path.
        while heading_stack and heading_stack[-1][0] >= level:
            heading_stack.pop()

        parent_titles = [stack_title for _, stack_title in heading_stack]

        if title:
            heading_stack.append((level, title))

        if not title:
            continue

        page_start = 0
        has_page_constraint = False

        if (
            page_offsets
            and isinstance(page_number, int)
            and 1 <= page_number <= len(page_offsets)
        ):
            page_start = page_offsets[page_number - 1]
            has_page_constraint = True

        # Search from the later of:
        # - the page where the TOC says the section starts,
        # - just after the previously found heading.
        search_from = max(page_start, last_found_index + 1)

        heading_index = _find_heading_index(
            text=working_text,
            title=title,
            start_index=search_from,
        )

        # If the heading was not found after the previous heading on the same
        # page, retry from the beginning of the TOC page.
        if heading_index == -1 and has_page_constraint and search_from > page_start:
            heading_index = _find_heading_index(
                text=working_text,
                title=title,
                start_index=page_start,
            )

        if heading_index == -1:
            continue

        indexes.append(
            {
                "title": title,
                "index": heading_index,
                "level": section_tag,
                "page": page_number,
                "section_path": parent_titles + [title],
            }
        )

        last_found_index = heading_index

    # Sort section markers chronologically by their character index in text.
    indexes.sort(key=lambda item: item["index"])

    # 5. If no TOC heading could be located, return the whole document as one chunk.
    if not indexes:
        if working_text.strip():
            chunks.append(
                _make_text_chunk(
                    source_id=source_id,
                    filename_base=filename_base,
                    text=working_text,
                    title="full_document",
                    level="h0",
                    page=1,
                    section_path=["full_document"],
                    start_index=0,
                    end_index=len(working_text),
                )
            )

        return chunks, image_chunks

    # 6. Handle initial preface/front-matter/random text before the first TOC heading.
    first_heading_index = indexes[0]["index"]

    if first_heading_index > 0:
        initial_text = working_text[:first_heading_index]

        if initial_text.strip():
            chunks.append(
                _make_text_chunk(
                    source_id=source_id,
                    filename_base=filename_base,
                    text=initial_text,
                    title="front_matter",
                    level="h0",
                    page=1,
                    section_path=["front_matter"],
                    start_index=0,
                    end_index=first_heading_index,
                )
            )

    # 7. Build chunks for identified sections.
    for i, section in enumerate(indexes):
        start_index = section["index"]
        end_index = indexes[i + 1]["index"] if (i + 1) < len(indexes) else len(working_text)

        chunk_text = working_text[start_index:end_index]

        if not chunk_text.strip():
            continue

        chunks.append(
            _make_text_chunk(
                source_id=source_id,
                filename_base=filename_base,
                text=chunk_text,
                title=section["title"],
                level=section["level"],
                page=section.get("page"),
                section_path=section.get("section_path", [section["title"]]),
                start_index=start_index,
                end_index=end_index,
            )
        )

    return chunks, image_chunks