
import os
import time
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

from backend.retrieval import retrieve_chunks
from backend.generator import generate_answer
from backend.ingestion import extract_pdf, chunk_text
from backend.vector_store import store_chunks, collection, list_documents


# ==========================================
# PHOENIX CONFIGURATION
# ==========================================

resource = Resource.create({
    "service.name": "phoenix-mini-rag"
})

provider = TracerProvider(resource=resource)

PHOENIX_ENDPOINT = os.getenv(
    "PHOENIX_ENDPOINT",
    "http://127.0.0.1:6006/v1/traces"
)

exporter = OTLPSpanExporter(
    endpoint=PHOENIX_ENDPOINT
)

provider.add_span_processor(
    BatchSpanProcessor(exporter)
)

trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Phoenix Mini RAG API",
    version="1.1.0"
)


class QuestionRequest(BaseModel):
    question: str


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Phoenix Mini RAG API is running!",
        "version": "1.1.0"
    }


# ==========================================
# HEALTH ENDPOINT
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "total_chunks": collection.count(),
        "total_documents": len(list_documents())
    }


# ==========================================
# DOCUMENT LIST ENDPOINT
# ==========================================

@app.get("/documents")
def get_documents():

    documents = list_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }


# ==========================================
# PDF INGESTION ENDPOINT
# ==========================================

@app.post("/ingest")
async def ingest_pdf(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name

    if not filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required."
        )

    if Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    temp_path = None

    try:

        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty."
            )

        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:

            temp_file.write(file_content)
            temp_path = temp_file.name

        with tracer.start_as_current_span(
            "document_ingestion"
        ) as ingestion_span:

            ingestion_span.set_attribute(
                "document.filename",
                filename
            )

            ingestion_span.set_attribute(
                "document.size_bytes",
                len(file_content)
            )

            # Extract PDF text
            extraction_start = time.perf_counter()

            text = extract_pdf(temp_path)

            extraction_time = (
                time.perf_counter() - extraction_start
            )

            if not text or not text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="No readable text found in this PDF."
                )

            # Split extracted text into chunks
            chunks = chunk_text(
                text,
                chunk_size=120,
                overlap=30
            )

            if not chunks:
                raise HTTPException(
                    status_code=400,
                    detail="Could not create chunks from this PDF."
                )

            # Generate embeddings and store in ChromaDB
            storage_start = time.perf_counter()

            chunks_stored = store_chunks(
                chunks,
                source=filename
            )

            storage_time = (
                time.perf_counter() - storage_start
            )

            ingestion_span.set_attribute(
                "document.chunk_count",
                chunks_stored
            )

            ingestion_span.set_attribute(
                "document.extraction_time_seconds",
                extraction_time
            )

            ingestion_span.set_attribute(
                "document.storage_time_seconds",
                storage_time
            )

            ingestion_span.set_attribute(
                "document.status",
                "success"
            )

        return {
            "status": "success",
            "message": "PDF uploaded and indexed successfully.",
            "filename": filename,
            "chunks_stored": chunks_stored,
            "total_collection_chunks": collection.count(),
            "total_documents": len(list_documents()),
            "extraction_time_seconds": round(
                extraction_time, 4
            ),
            "storage_time_seconds": round(
                storage_time, 4
            )
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"PDF ingestion failed: {str(e)}"
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()


# ==========================================
# RAG ASK ENDPOINT
# ==========================================

@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    retrieval_time = 0
    generation_time = 0

    try:

        with tracer.start_as_current_span(
            "rag_pipeline"
        ) as rag_span:

            rag_span.set_attribute(
                "input.value",
                question
            )

            start_time = time.perf_counter()

            # ----------------------------------
            # RETRIEVAL
            # ----------------------------------

            retrieval_start = time.perf_counter()

            with tracer.start_as_current_span(
                "retrieval"
            ) as retrieval_span:

                chunks, sources = retrieve_chunks(
                    question,
                    return_sources=True
                )

                retrieval_time = (
                    time.perf_counter() - retrieval_start
                )

                retrieval_span.set_attribute(
                    "retrieval.chunk_count",
                    len(chunks)
                )

                retrieval_span.set_attribute(
                    "retrieval.duration_seconds",
                    retrieval_time
                )

            # ----------------------------------
            # CHECK RETRIEVED CONTENT
            # ----------------------------------

            if not chunks:

                answer = (
                    "No relevant document content found."
                )

                rag_span.set_attribute(
                    "output.value",
                    answer
                )

                rag_span.set_attribute(
                    "rag.status",
                    "no_context"
                )

                return {
                    "question": question,
                    "answer": answer,
                    "retrieved_chunks": 0,
                    "sources": [],
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "total_tokens": 0,
                    "retrieval_time_seconds": round(
                        retrieval_time, 4
                    ),
                    "generation_time_seconds": 0,
                    "total_time_seconds": round(
                        time.perf_counter() - start_time, 4
                    )
                }

            context = "\n\n".join(chunks)

            # ----------------------------------
            # GENERATION
            # ----------------------------------

            generation_start = time.perf_counter()

            with tracer.start_as_current_span(
                "generation"
            ) as generation_span:

                generation_result = generate_answer(
                    question,
                    context,
                    return_usage=True
                )

                answer = generation_result["answer"]
                usage = generation_result["usage"]

                generation_time = (
                    time.perf_counter() - generation_start
                )

                generation_span.set_attribute(
                    "llm.model",
                    usage["model"]
                )

                generation_span.set_attribute(
                    "llm.token_count.prompt",
                    usage["input_tokens"]
                )

                generation_span.set_attribute(
                    "llm.token_count.completion",
                    usage["output_tokens"]
                )

                generation_span.set_attribute(
                    "llm.token_count.total",
                    usage["total_tokens"]
                )

                generation_span.set_attribute(
                    "llm.total_duration_ns",
                    usage["total_duration_ns"]
                )

                generation_span.set_attribute(
                    "llm.prompt_eval_duration_ns",
                    usage["prompt_eval_duration_ns"]
                )

                generation_span.set_attribute(
                    "llm.generation_duration_ns",
                    usage["generation_duration_ns"]
                )

                generation_span.set_attribute(
                    "llm.answer_length",
                    len(answer)
                )

                generation_span.set_attribute(
                    "llm.duration_seconds",
                    generation_time
                )

            # ----------------------------------
            # PIPELINE OUTPUT
            # ----------------------------------

            total_time = (
                time.perf_counter() - start_time
            )

            rag_span.set_attribute(
                "output.value",
                answer
            )

            rag_span.set_attribute(
                "rag.retrieved_chunks",
                len(chunks)
            )

            rag_span.set_attribute(
                "rag.total_duration_seconds",
                total_time
            )

            rag_span.set_attribute(
                "rag.status",
                "success"
            )

            # ----------------------------------
            # API RESPONSE
            # ----------------------------------

            return {
                "question": question,
                "answer": answer,
                "retrieved_chunks": len(chunks),
                "sources": sources,
                "input_tokens": usage["input_tokens"],
                "output_tokens": usage["output_tokens"],
                "total_tokens": usage["total_tokens"],
                "retrieval_time_seconds": round(
                    retrieval_time, 4
                ),
                "generation_time_seconds": round(
                    generation_time, 4
                ),
                "total_time_seconds": round(
                    total_time, 4
                )
            }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
