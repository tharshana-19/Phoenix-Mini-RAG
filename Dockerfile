
# -----------------------------------
# BASE IMAGE
# -----------------------------------

FROM python:3.11-slim

# -----------------------------------
# WORKING DIRECTORY
# -----------------------------------

WORKDIR /app

# -----------------------------------
# PYTHON CONFIGURATION
# -----------------------------------

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# -----------------------------------
# INSTALL DEPENDENCIES
# -----------------------------------

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# -----------------------------------
# COPY APPLICATION FILES
# -----------------------------------

COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY documents/ ./documents/

# -----------------------------------
# CREATE CHROMADB DIRECTORY
# -----------------------------------

RUN mkdir -p /app/chroma_db

# -----------------------------------
# DEFAULT BACKEND PORT
# -----------------------------------

EXPOSE 8000
EXPOSE 8501

# -----------------------------------
# DEFAULT COMMAND
# -----------------------------------

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
