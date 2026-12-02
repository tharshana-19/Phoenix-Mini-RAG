
import ollama

from backend.vector_store import collection


# ==========================================
# CONFIGURATION
# ==========================================

EMBEDDING_MODEL = "nomic-embed-text:latest"


# ==========================================
# RETRIEVE RELEVANT CHUNKS
# ==========================================

def retrieve_chunks(question, top_k=3, return_sources=False):

    total_chunks = collection.count()

    if total_chunks == 0:
        if return_sources:
            return [], []
        return []

    # Generate query embedding
    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=question
    )

    query_embedding = response["embeddings"][0]

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_chunks),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    documents = results["documents"][0] or []
    metadatas = results["metadatas"][0] or []
    distances = results["distances"][0] or []

    sources = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        metadata = metadata or {}

        sources.append({
            "source": metadata.get("source", "Unknown"),
            "chunk_index": metadata.get("chunk_index"),
            "content": document,
            "distance": distance
        })

    # Print retrieval information
    print("\n================================")
    print(" RETRIEVAL RESULTS")
    print("================================")

    print("Retrieved chunks:", len(documents))

    for index, source in enumerate(sources):

        print(f"\nChunk {index + 1}")
        print("Source:", source["source"])
        print("Distance:", source["distance"])
        print("Content:", source["content"][:150], "...")

    if return_sources:
        return documents, sources

    return documents
