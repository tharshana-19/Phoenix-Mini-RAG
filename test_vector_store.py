
from backend.ingestion import extract_pdf, chunk_text
from backend.vector_store import store_chunks

pdf_path = "documents/AI_Notes.pdf"

text = extract_pdf(pdf_path)

chunks = chunk_text(text)

store_chunks(chunks)
