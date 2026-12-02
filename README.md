# Phoenix Mini-RAG

An end-to-end Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents, ask questions, and receive context-aware AI answers with source references.

Built using FastAPI, Streamlit, ChromaDB, Ollama, Arize Phoenix, and Docker.

## Features

- PDF document upload and ingestion
- Text extraction and overlapping chunking
- Semantic search using vector embeddings
- ChromaDB vector storage
- Qwen3-powered answer generation
- Source references with retrieved content
- Interactive Streamlit chat interface
- Document management
- Token usage and response-time metrics
- RAGAS-based evaluation
- Arize Phoenix observability and tracing
- Docker Compose deployment

## Architecture

```text
             User
              |
              v
       Streamlit Frontend
              |
              v
         FastAPI Backend
              |
       +------+------+
       |             |
       v             v
  PDF Ingestion   Question
       |             |
       v             v
  Text Chunking  Embedding
       |             |
       v             v
       ChromaDB Vector Store
              |
              v
       Relevant Context
              |
              v
         Ollama / Qwen3
              |
              v
       Generated Answer
              |
              v
       Sources + Metrics

       Arize Phoenix
       (Observability)
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| LLM | Qwen3 |
| Embeddings | Nomic Embed Text |
| Vector Database | ChromaDB |
| LLM Runtime | Ollama |
| Evaluation | RAGAS |
| Observability | Arize Phoenix |
| Deployment | Docker, Docker Compose |
| Language | Python 3.11 |

## Project Structure

```text
Phoenix-Mini-RAG/
|
|-- backend/
|   |-- main.py
|   |-- ingestion.py
|   |-- ingest.py
|   |-- retrieval.py
|   |-- generator.py
|   |-- vector_store.py
|
|-- frontend/
|   |-- app.py
|
|-- documents/
|   |-- .gitkeep
|
|-- evaluation/
|   |-- generate_eval_data.py
|   |-- run_evaluation.py
|   |-- test_questions.json
|   |-- results/
|
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- .dockerignore
|-- .gitignore
|-- README.md
```

## Prerequisites

- Python 3.11
- Docker Desktop
- Ollama
- Git

## Ollama Setup

Install Ollama and pull the required models:

```bash
ollama pull qwen3:latest
ollama pull nomic-embed-text:latest
ollama pull llama3:latest
```

Qwen3 is used for answer generation, Nomic for embeddings, and Llama3 for evaluation.

Ensure Ollama is running before starting the application.

## Run Locally

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Phoenix-Mini-RAG
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI backend:

```bash
uvicorn backend.main:app --reload
```

In another terminal, activate the environment and start Streamlit:

```bash
streamlit run frontend/app.py
```

Open the application:

- Frontend: http://localhost:8501
- Backend API: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Phoenix dashboard: http://localhost:6006

## Docker Deployment

Make sure Docker Desktop and Ollama are running.

Build and start all services:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

Access the services:

- Streamlit: http://localhost:8501
- FastAPI: http://localhost:8000
- Phoenix: http://localhost:6006

Stop the services:

```bash
docker compose down
```

Ollama runs on the host machine and is accessed by Docker through `host.docker.internal`.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/documents` | List indexed documents |
| POST | `/ingest` | Upload and index a PDF |
| POST | `/ask` | Ask a question |

Interactive API documentation is available at `/docs`.

## RAGAS Evaluation

The project includes a RAGAS evaluation workflow with 10 test cases.

Recorded evaluation results:

| Metric | Score |
|---|---:|
| Faithfulness | 0.7324 |
| Answer Relevancy | 0.8292 |
| Context Precision | 0.9000 |
| Context Recall | 0.8333 |

These scores are evaluation results from the configured test dataset and LLM-based evaluator. They may vary across evaluation runs and models.

Evaluation scripts and results are available in the `evaluation/` directory.

## Observability

Arize Phoenix is integrated for LLM application tracing and observability.

It helps inspect application traces and monitor retrieval and generation workflows.

Dashboard: http://localhost:6006

## Notes

- PDF files and local vector database files are excluded from Git.
- Upload your own PDF documents through the application.
- Ollama models must be available locally.
- Chat history is maintained in the Streamlit session.
- Evaluation scores are dependent on the test dataset and evaluator.

## Future Improvements

- Persistent conversation history
- Advanced retrieval strategies
- Improved evaluation and benchmarking
- Authentication and user management
- Production deployment

## Author

Developed as an AI engineering project to explore practical RAG architecture, LLM integration, vector databases, evaluation, observability, and containerized deployment.
