
import json
import os
import asyncio

from openai import AsyncOpenAI

from ragas.llms import llm_factory
from ragas.embeddings.base import embedding_factory

from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DATASET_PATH = "evaluation/results/ragas_dataset.json"
RESULT_PATH = "evaluation/results/ragas_scores.json"

OLLAMA_URL = "http://127.0.0.1:11434/v1"

EVALUATOR_MODEL = "llama3:latest"
EMBEDDING_MODEL = "nomic-embed-text:latest"


# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

def load_dataset():

    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not isinstance(dataset, list):
        raise ValueError("Dataset must contain a JSON list.")

    print(f"\nTotal test cases loaded: {len(dataset)}")

    return dataset


# --------------------------------------------------
# PREPARE CONTEXTS
# --------------------------------------------------

def prepare_contexts(contexts):

    if not contexts:
        return []

    if isinstance(contexts, str):
        contexts = [contexts]

    return [
        str(context)[:800]
        for context in contexts[:2]
    ]


# --------------------------------------------------
# INITIALIZE EVALUATOR
# --------------------------------------------------

def initialize_evaluator():

    llm_client = AsyncOpenAI(
        api_key="ollama",
        base_url=OLLAMA_URL,
    )

    embedding_client = AsyncOpenAI(
        api_key="ollama",
        base_url=OLLAMA_URL,
    )

    evaluator_llm = llm_factory(
        EVALUATOR_MODEL,
        provider="openai",
        client=llm_client,
        temperature=0.0,
        max_tokens=4096,
    )

    evaluator_embeddings = embedding_factory(
        "openai",
        model=EMBEDDING_MODEL,
        client=embedding_client,
    )

    return evaluator_llm, evaluator_embeddings


# --------------------------------------------------
# EVALUATE SINGLE TEST CASE
# --------------------------------------------------

async def evaluate_test_case(index, total, item, metrics):

    print(f"\nProcessing question: {index + 1}/{total}")

    question = str(item["user_input"])[:500]
    answer = str(item["response"])[:1200]
    contexts = prepare_contexts(item["retrieved_contexts"])
    reference = str(item["reference"])[:800]

    results = {
        "question": question,
        "scores": {},
    }

    # Each metric receives ONLY its required arguments.

    metric_inputs = {
        "faithfulness": {
            "user_input": question,
            "response": answer,
            "retrieved_contexts": contexts,
        },

        "answer_relevancy": {
            "user_input": question,
            "response": answer,
        },

        "context_precision": {
            "user_input": question,
            "reference": reference,
            "retrieved_contexts": contexts,
        },

        "context_recall": {
            "user_input": question,
            "reference": reference,
            "retrieved_contexts": contexts,
        },
    }

    for metric_name, metric in metrics.items():

        try:

            score = await metric.ascore(
                **metric_inputs[metric_name]
            )

            score_value = float(score.value)

            results["scores"][metric_name] = score_value

            print(f"{metric_name}: {score_value:.4f}")

        except Exception as error:

            results["scores"][metric_name] = None

            print(f"{metric_name} ERROR: {error}")

    return results


# --------------------------------------------------
# MAIN EVALUATION
# --------------------------------------------------

async def main():

    print("\n================================")
    print(" PHOENIX MINI RAG - RAGAS EVALUATION")
    print("================================")

    dataset = load_dataset()

    evaluator_llm, evaluator_embeddings = initialize_evaluator()

    metrics = {

        "faithfulness": Faithfulness(
            llm=evaluator_llm
        ),

        "answer_relevancy": AnswerRelevancy(
            llm=evaluator_llm,
            embeddings=evaluator_embeddings,
        ),

        "context_precision": ContextPrecision(
            llm=evaluator_llm
        ),

        "context_recall": ContextRecall(
            llm=evaluator_llm
        ),
    }

    all_results = []

    for index, item in enumerate(dataset):

        result = await evaluate_test_case(
            index,
            len(dataset),
            item,
            metrics,
        )

        all_results.append(result)

        # Save after every test case to preserve progress.

        os.makedirs(
            os.path.dirname(RESULT_PATH),
            exist_ok=True,
        )

        with open(
            RESULT_PATH,
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                all_results,
                file,
                indent=4,
                ensure_ascii=False,
            )

    # ----------------------------------------------
    # FINAL RESULTS
    # ----------------------------------------------

    print("\n================================")
    print(" FINAL RAGAS EVALUATION RESULTS")
    print("================================")

    metric_names = [
        "faithfulness",
        "answer_relevancy",
        "context_precision",
        "context_recall",
    ]

    for metric_name in metric_names:

        scores = [
            result["scores"][metric_name]
            for result in all_results
            if result["scores"].get(metric_name) is not None
        ]

        if scores:

            average = sum(scores) / len(scores)

            print(
                f"{metric_name}: {average:.4f} "
                f"({len(scores)}/{len(all_results)} scored)"
            )

        else:

            print(f"{metric_name}: No valid scores")

    print("\nEvaluation completed!")

    print(f"Results saved to: {RESULT_PATH}")


# --------------------------------------------------
# EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    asyncio.run(main())
