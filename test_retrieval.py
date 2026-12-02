
from backend.retrieval import retrieve_chunks

question = "What is Machine Learning?"

results = retrieve_chunks(question)

print("\nFinal retrieved context:")
for result in results:
    print(result)
