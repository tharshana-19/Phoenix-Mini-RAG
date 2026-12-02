
import json
from pathlib import Path

from backend.retrieval import retrieve_chunks
from backend.generator import generate_answer


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
QUESTIONS_FILE = BASE_DIR / "evaluation" / "test_questions.json"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"
OUTPUT_FILE = RESULTS_DIR / "ragas_dataset.json"


def generate_evaluation_dataset():

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Load evaluation questions
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    evaluation_data = []

    print("\nStarting RAG evaluation data generation...\n")

    for index, item in enumerate(questions, start=1):

        question = item["question"]
        ground_truth = item["ground_truth"]

        print(f"Processing question {index}/{len(questions)}")
        print(f"Question: {question}")

        # Retrieve relevant document chunks
        chunks = retrieve_chunks(question)

        if not chunks:
            answer = "No relevant document content found."
        else:
            context = "\n\n".join(chunks)
            answer = generate_answer(question, context)

        # Prepare Ragas-compatible record
        record = {
            "user_input": question,
            "response": answer,
            "retrieved_contexts": chunks,
            "reference": ground_truth
        }

        evaluation_data.append(record)

        print(f"Retrieved chunks: {len(chunks)}")
        print(f"Answer generated: {len(answer)} characters")
        print("-" * 60)

    # Save dataset
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            evaluation_data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nEvaluation dataset generated successfully!")
    print(f"Total questions: {len(evaluation_data)}")
    print(f"Saved at: {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_evaluation_dataset()
