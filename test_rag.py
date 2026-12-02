
from backend.retrieval import retrieve_chunks
from backend.generator import generate_answer


question = input("Ask your PDF: ")

# Step 1: Retrieve relevant chunks
context_chunks = retrieve_chunks(question)

# Step 2: Combine retrieved chunks
context = "\n\n".join(context_chunks)

# Step 3: Generate answer using Qwen3
answer = generate_answer(question, context)

print("\n========== RAG ANSWER ==========")
print(answer)
