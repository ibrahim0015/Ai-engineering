
from pathlib import Path
from pypdf import PdfReader
import chromadb

BASE_DIR = Path(__file__).resolve().parent
FILE_PATH = BASE_DIR / "iso27001.pdf"

def index_document():

    # 1. Load PDF
    reader = PdfReader(str(FILE_PATH))

    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    # 2. Chunking
    chunk_size = 500
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i + chunk_size])

    # 3. Prepare metadata
    metadatas = []

    for chunk_id, chunk in enumerate(chunks):
        metadatas.append({
            "document_name": FILE_PATH.name,
            "chunk_id": chunk_id,
            "source": "pdf"
        })

    # 4. Connect to ChromaDB
    client = chromadb.PersistentClient(
    path=str(BASE_DIR / "chroma"))

    # Rebuild this collection to avoid stale chunks
    try:
        client.delete_collection(name="iso27001")
    except Exception:
        pass

    collection = client.create_collection(name="iso27001")

    # 5. Store documents
    collection.upsert(
        documents=chunks,
        metadatas=metadatas,
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )

    print(f"Successfully indexed {len(chunks)} chunks.")


if __name__ == "__main__":
    index_document()
