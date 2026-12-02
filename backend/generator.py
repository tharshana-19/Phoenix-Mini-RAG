
import ollama


def generate_answer(question, context, return_usage=False):

    prompt = f"""
You are a helpful document-based AI assistant.

Answer the user's question using ONLY the
provided document context.

If the answer is not available in the context,
clearly say that the document does not contain
enough information.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = ollama.chat(
        model="qwen3:latest",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response["message"]["content"]

    if not return_usage:
        return answer

    usage = {
        "model": "qwen3:latest",
        "input_tokens": response.get("prompt_eval_count", 0) or 0,
        "output_tokens": response.get("eval_count", 0) or 0,
        "total_duration_ns": response.get("total_duration", 0) or 0,
        "prompt_eval_duration_ns": response.get("prompt_eval_duration", 0) or 0,
        "generation_duration_ns": response.get("eval_duration", 0) or 0
    }

    usage["total_tokens"] = (
        usage["input_tokens"] + usage["output_tokens"]
    )

    return {
        "answer": answer,
        "usage": usage
    }
