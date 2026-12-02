
from backend.ingestion import extract_pdf, chunk_text
from backend.vector_store import store_chunks, verify_collection

PDF_PATH = "documents/AI_Notes.pdf"

def main():
    print("\n================================")
    print(" PHOENIX MINI RAG - INGESTION")
    print("================================")

    # Step 1: Extract PDF text
    text = extract_pdf(PDF_PATH)

    # Step 2: Split text into smaller chunks
    chunks = chunk_text(
        text,
        chunk_size=120,
        overlap=30
    )

    print("\nGenerated chunks:", len(chunks))

    # Step 3: Generate embeddings and store chunks
    store_chunks(chunks)

    # Step 4: Verify ChromaDB
    verify_collection()

    print("\nDocument ingestion completed successfully!")

if __name__ == "__main__":
    main()
