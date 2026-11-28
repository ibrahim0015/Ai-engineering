# PDF-Based RAG Web Application with FastAPI

A Retrieval-Augmented Generation (RAG) web application that allows users to ask questions about PDF documents using hybrid search and Google's Gemini API.

## Features

- PDF text extraction and chunking using PyPDF.
- Vector search using ChromaDB.
- Keyword-based retrieval using BM25.
- Hybrid search using Reciprocal Rank Fusion (RRF).
- Context retrieval and answer generation using Google Gemini.
- FastAPI backend with an HTML frontend.
- Optimized initialization using FastAPI Lifespan to avoid repeatedly loading and processing documents.

## Tech Stack

- **Backend:** Python, FastAPI
- **Frontend:** HTML, CSS
- **Vector Database:** ChromaDB
- **Retrieval:** BM25, NumPy, RRF
- **LLM:** Google Gemini
- **PDF Processing:** PyPDF

## Project Structure

```text
├── main.py
├── rag.py
├── indexing.py
├── templates/
│   └── index.html
├── system_instructions.md
├── requirements.txt
├── .env
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_REPOSITORY_NAME
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file and add your Gemini API key:

```env
api_key=YOUR_GEMINI_API_KEY
```

4. Place your PDF document in the project root directory with the filename `iso27001.pdf`.

5. Generate the vector database:

```bash
python indexing.py
```

6. Start the FastAPI development server:

```bash
fastapi dev main.py
```

7. Open the application:

```text
http://127.0.0.1:8000
```

## How It Works

The application processes and indexes PDF documents separately from question answering.

During indexing, PDF text is extracted, divided into chunks, and stored in ChromaDB.

When a user submits a question, the application performs vector search and BM25 keyword search. Their results are combined using Reciprocal Rank Fusion (RRF), and the retrieved context is passed to Gemini to generate an answer.

FastAPI Lifespan initializes the RAG components once when the application starts, improving efficiency by avoiding repeated initialization for every question.

## Future Improvements

- Support for multiple PDF documents.
- Improved chunking and retrieval strategies.
- Retrieval evaluation and performance optimization.
- Better frontend and user experience.