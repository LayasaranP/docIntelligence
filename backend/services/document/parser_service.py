"""PDF Processing Module using PyMuPDF (fitz).

This module provides utility functions for working with PDF documents, including
extracting lowercased text content across all pages and extracting embedded
images directly to disk.
"""

import os
from typing import Tuple
import pymupdf as py


def extract_text_from_pdf(pdf_path: str) -> Tuple[str, py.Document]:
    """Extracts lowercased text from all pages of a PDF file.

    Args:
        pdf_path (str): Path to the target PDF file.

    Returns:
        Tuple[str, py.Document]: A tuple containing:
            - The full concatenated lowercased text from the PDF.
            - The opened PyMuPDF Document object (caller is responsible for closing).

    Raises:
        FileNotFoundError: If the specified `pdf_path` does not exist.
        py.FileDataError: If the file is not a valid PDF or is corrupted.
        Exception: Captures general exceptions during PDF parsing.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"The PDF file was not found at path: {pdf_path}")

    try:
        doc = py.open(pdf_path)
        text = ""
        for page_number in range(len(doc)):
            page = doc.load_page(page_number)
            text += page.get_text("text").lower()
        return text, doc
  
    except py.FileDataError as e:
        raise py.FileDataError(f"Failed to open PDF due to corruption or invalid format: {e}") from e
    except Exception as e:
        raise RuntimeError(f"An unexpected error occurred while processing '{pdf_path}': {e}") from e


def extract_images_from_pdf(pdf_path: str, output_dir: str = "extracted_images") -> int:
    """Extracts all raster images embedded in a PDF file and saves them to disk.

    Args:
        pdf_path (str): Path to the target PDF file.
        output_dir (str, optional): Folder directory where extracted images
            will be saved. Defaults to "extracted_images".

    Returns:
        int: The total count of images successfully extracted and saved.

    Raises:
        FileNotFoundError: If the input PDF file does not exist.
        py.FileDataError: If the file cannot be opened as a valid PDF.
        OSError: If directory creation or image writing fails due to I/O permissions.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"The PDF file was not found at path: {pdf_path}")

    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as e:
        raise OSError(f"Failed to create output directory '{output_dir}': {e}") from e

    image_count = 0

    try:
        doc = py.open(pdf_path)

        for page_index in range(len(doc)):
            page = doc[page_index]
            image_list = page.get_images(full=True)

            for img_index, img in enumerate(image_list, start=1):
                xref = img[0]

                try:
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]

                    image_filename = f"page_{page_index + 1}_img_{img_index}.{image_ext}"
                    image_path = os.path.join(output_dir, image_filename)

                    with open(image_path, "wb") as img_file:
                        img_file.write(image_bytes)

                    image_count += 1

                except Exception as img_err:
                    print(f"Warning: Failed to extract image (xref: {xref}) on page {page_index + 1}: {img_err}")

        doc.close()
        return image_count

    except py.FileDataError as e:
        raise py.FileDataError(f"Failed to parse PDF for image extraction: {e}") from e
    except Exception as e:
        raise RuntimeError(f"An error occurred while extracting images from '{pdf_path}': {e}") from e