from google import genai
from google.genai.types import GenerateContentConfig

import os
from pathlib import Path
from dotenv import load_dotenv

from collections import defaultdict

from rank_bm25 import BM25Okapi
import numpy as np
import chromadb


BASE_DIR = Path(__file__).resolve().parent
load_dotenv()


class RAGAssistant:

    def __init__(self):

        print("Initializing RAG system...")

        # 1. Connect to ChromaDB
        client = chromadb.PersistentClient(path=str(BASE_DIR / "chroma"))

        self.collection = client.get_collection(
            name="iso27001"
        )

        # 2. Load documents and metadata
        results = self.collection.get(
            include=["documents", "metadatas"]
        )

        self.documents = results["documents"]
        self.metadata = results["metadatas"]
        self.ids = results["ids"]

        # 3. Build BM25 index
        tokenized_docs = [
            doc.lower().split()
            for doc in self.documents
        ]

        self.bm25 = BM25Okapi(tokenized_docs)

        # 4. Initialize Gemini
        self.genai_client = genai.Client(
            api_key=os.getenv("api_key")
        )

        # 5. Load system instructions
        with open(
            BASE_DIR / "system_instructions.md",
            "r",
            encoding="utf-8"
        ) as f:
            self.instructions = f.read()

        print("RAG system initialized successfully.")

    def ask(self, query):

        # VECTOR SEARCH
        vector_results = self.collection.query(
            query_texts=[query],
            n_results=5
        )

        vector_ids = vector_results["ids"][0]

        # BM25 SEARCH
        bm25_scores = self.bm25.get_scores(
            query.lower().split()
        )

        bm25_indices = np.argsort(
            bm25_scores
        )[::-1][:10]

        bm25_ids = [
            self.ids[i]
            for i in bm25_indices
        ]

        # RRF
        k = 60
        rrf_scores = defaultdict(float)

        for rank, doc_id in enumerate(vector_ids, start=1):
            rrf_scores[doc_id] += 1 / (k + rank)

        for rank, doc_id in enumerate(bm25_ids, start=1):
            rrf_scores[doc_id] += 1 / (k + rank)

        reranked_results = sorted(
            rrf_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        # GENERATE CONTEXT
        top_k = 3
        context = ""

        # Map IDs to documents and metadata
        document_lookup = {
            doc_id: (doc, meta)
            for doc_id, doc, meta in zip(
                self.ids,
                self.documents,
                self.metadata
            )
        }

        for doc_id, score in reranked_results[:top_k]:

            doc, metadata = document_lookup[doc_id]

            context += f"""
Document: {metadata['document_name']}
Chunk ID: {metadata['chunk_id']}

Content:
{doc}

"""

        # GENERATE ANSWER
        response = self.genai_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"""
Context:
{context}

Question:
{query}
""",
            config=GenerateContentConfig(
                system_instruction=self.instructions
            )
        )

        return response.text
