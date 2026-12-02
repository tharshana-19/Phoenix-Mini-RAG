
import hashlib
import ollama
import chromadb


# ==========================================
# CONFIGURATION
# ==========================================

DB_PATH = "./chroma_db"
COLLECTION_NAME = "phoenix_rag"
EMBEDDING_MODEL = "nomic-embed-text:latest"


# ==========================================
# CONNECT TO CHROMADB
# ==========================================

client = chromadb.PersistentClient(
    path=DB_PATH
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ==========================================
# GENERATE EMBEDDINGS
# ==========================================

def generate_embedding(text):

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=text
    )

    return response["embeddings"][0]


# ==========================================
# STORE CHUNKS
# ==========================================

def store_chunks(chunks, source="AI_Notes.pdf"):

    if not chunks:
        raise ValueError("No chunks provided for storage.")

    if not source or not source.strip():
        raise ValueError("Source filename cannot be empty.")

    source = source.strip()

    print("\n================================")
    print(" CHROMADB INGESTION")
    print("================================")

    # Delete only records belonging to this PDF
    existing_records = collection.get(
        where={"source": source}
    )

    existing_ids = existing_records["ids"]

    if existing_ids:
        collection.delete(ids=existing_ids)
        print(f"Previous records for {source} removed.")

    documents = []
    embeddings = []
    ids = []
    metadatas = []

    # Unique identifier for each PDF
    source_hash = hashlib.sha256(
        source.encode("utf-8")
    ).hexdigest()[:16]

    # Generate embeddings for each chunk
    for index, chunk in enumerate(chunks):

        if not chunk or not chunk.strip():
            continue

        embedding = generate_embedding(chunk)

        documents.append(chunk)
        embeddings.append(embedding)

        ids.append(
            f"{source_hash}_chunk_{index}"
        )

        metadatas.append({
            "chunk_index": index,
            "source": source
        })

        print(
            f"Processed chunk: {index + 1}/{len(chunks)}"
        )

    if not documents:
        raise ValueError("No valid chunks available to store.")

    # Add records to ChromaDB
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print("\nEmbeddings generated successfully!")
    print("Source:", source)
    print("Chunks stored:", len(documents))
    print("Collection count:", collection.count())

    return len(documents)


# ==========================================
# VERIFY COLLECTION
# ==========================================

def verify_collection():

    count = collection.count()

    print("\n================================")
    print(" COLLECTION VERIFICATION")
    print("================================")

    print("Collection name:", COLLECTION_NAME)
    print("Total stored chunks:", count)

    return count


# ==========================================
# LIST STORED DOCUMENTS
# ==========================================

def list_documents():

    records = collection.get(
        include=["metadatas"]
    )

    documents = sorted({
        metadata["source"]
        for metadata in records["metadatas"]
        if metadata and metadata.get("source")
    })

    return documents


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print("Vector store ready!")

    verify_collection()

    print("\nStored documents:")

    for document in list_documents():
        print("-", document)
