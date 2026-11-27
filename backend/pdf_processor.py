from pathlib import Path

from pypdf import PdfReader


def extract_document(filepath: str) -> list[dict]:
    """
    Extract text from PDF, TXT and Markdown documents.

    Args:
        filepath: Path of the uploaded document.

    Returns:
        A list containing extracted text and page metadata.

    Raises:
        ValueError: If the document is invalid or contains no text.
    """

    file_path = Path(filepath)

    # Check whether the file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    # Get file extension
    extension = file_path.suffix.lower()

    # Extract PDF content
    if extension == ".pdf":
        pages = extract_pdf(file_path)

    # Extract TXT and Markdown content
    elif extension in {".txt", ".md"}:
        pages = extract_text_file(file_path)

    else:
        raise ValueError(
            "Unsupported file format. "
            "Upload PDF, TXT or Markdown files."
        )

    # Remove empty pages
    pages = [
        page for page in pages
        if page["text"].strip()
    ]

    # Check whether text was extracted
    if not pages:
        raise ValueError(
            "No readable text found in the document. "
            "The PDF may be scanned or empty."
        )

    return pages


def extract_pdf(file_path: Path) -> list[dict]:
    """
    Extract text from every page of a PDF.
    """

    try:
        reader = PdfReader(str(file_path))

        # Check for encrypted PDF
        if reader.is_encrypted:
            try:
                result = reader.decrypt("")
                if result == 0:
                    raise ValueError(
                        "This PDF is password protected."
                    )
            except Exception as error:
                raise ValueError(
                    "Unable to read encrypted PDF."
                ) from error

        pages = []

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            if text.strip():
                pages.append({
                    "text": text.strip(),
                    "page": page_number
                })

        return pages

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Failed to extract PDF text: {error}"
        ) from error


def extract_text_file(file_path: Path) -> list[dict]:
    """
    Extract text from TXT and Markdown files.
    """

    try:
        with open(
            file_path,
            "r",
            encoding="utf-8-sig"
        ) as file:

            text = file.read()

        if not text.strip():
            raise ValueError(
                "The uploaded document is empty."
            )

        return [{
            "text": text.strip(),
            "page": 1
        }]

    except UnicodeDecodeError as error:
        raise ValueError(
            "Unable to read the file. "
            "Please upload a UTF-8 encoded text file."
        ) from error

    except OSError as error:
        raise ValueError(
            f"Failed to read document: {error}"
        ) from error