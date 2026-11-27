from config import Config


def chunk_text(
    pages: list[dict],
    chunk_size: int = Config.CHUNK_SIZE,
    chunk_overlap: int = Config.CHUNK_OVERLAP
) -> list[dict]:
    """
    Divide extracted document pages into smaller chunks.

    Args:
        pages: Extracted document pages.
        chunk_size: Maximum characters per chunk.
        chunk_overlap: Shared characters between chunks.

    Returns:
        A list containing text chunks and metadata.
    """

    # Validate chunk configuration
    if chunk_size <= 0:
        raise ValueError(
            "Chunk size must be greater than zero."
        )

    if chunk_overlap < 0:
        raise ValueError(
            "Chunk overlap cannot be negative."
        )

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    chunks = []

    # Calculate movement between chunks
    step = chunk_size - chunk_overlap

    for page_data in pages:

        text = page_data["text"].strip()

        page_number = page_data["page"]

        if not text:
            continue

        start = 0

        chunk_index = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:

                chunks.append({
                    "text": chunk,
                    "page": page_number,
                    "chunk_index": chunk_index
                })

                chunk_index += 1

            start += step

    return chunks