
from backend.ingestion import extract_pdf, chunk_text

pdf_path = "documents/AI_Notes.pdf"

text = extract_pdf(pdf_path)

chunks = chunk_text(text)

print("\nFirst chunk:")
print(chunks[0])
