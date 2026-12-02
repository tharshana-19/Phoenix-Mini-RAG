
from pypdf import PdfReader


# --------------------------------------------------
# PDF TEXT EXTRACTION
# --------------------------------------------------

def extract_pdf(file_path):
    """Extract text from a PDF document."""

    reader = PdfReader(file_path)

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text and text.strip():
            extracted_pages.append(text.strip())

    extracted_text = "\n\n".join(extracted_pages)

    print("\n================================")
    print(" PDF EXTRACTION")
    print("================================")

    print("Total pages:", len(reader.pages))
    print("Total characters:", len(extracted_text))

    if not extracted_text.strip():
        raise ValueError("No text could be extracted from the PDF.")

    print("PDF extraction completed!")

    return extracted_text


# --------------------------------------------------
# TEXT CHUNKING
# --------------------------------------------------

def chunk_text(text, chunk_size=120, overlap=30):
    """
    Split text into smaller overlapping word-based chunks.

    chunk_size: Maximum words per chunk.
    overlap: Number of repeated words between chunks.
    """

    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk_size or overlap.")

    words = text.split()

    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(words), step):

        end = start + chunk_size

        chunk_words = words[start:end]

        if not chunk_words:
            continue

        chunk = " ".join(chunk_words)

        chunks.append(chunk)

    print("\n================================")
    print(" TEXT CHUNKING")
    print("================================")

    print("Total words:", len(words))
    print("Chunk size:", chunk_size, "words")
    print("Overlap:", overlap, "words")
    print("Total chunks:", len(chunks))

    for index, chunk in enumerate(chunks, start=1):

        print(
            f"Chunk {index}: "
            f"{len(chunk.split())} words"
        )

    return chunks
