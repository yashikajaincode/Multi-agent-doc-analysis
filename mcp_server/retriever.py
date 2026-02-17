import hashlib
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.utils import embedding_functions

from core.config import get_settings
from core.logger import get_logger
from mcp_server.models import RetrievedChunk

logger = get_logger(__name__)
settings = get_settings()

COLLECTION_NAME = "knowledge_base"

# Handles document indexing and semantic search using ChromaDB.
# build_index() runs at startup. retrieve() is called on every tool invocation.
class DocumentRetriever:

    def __init__(self):
        self._collection = None

    def build_index(self) -> int:
        logger.info("Building ChromaDB index...")

        client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self._collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=embed_fn,
            metadata={"hnsw:space": "cosine"},
        )

        kb_path = Path(settings.knowledge_base_dir)
        doc_files = sorted(kb_path.glob("*.md"))
        if not doc_files:
            raise FileNotFoundError(f"No .md files found in {kb_path.resolve()}")

        ids, docs, metas = [], [], []
        for doc_file in doc_files:
            chunks = self._chunk(doc_file)
            for i, chunk in enumerate(chunks):
                ids.append(hashlib.md5(f"{doc_file.name}:{i}".encode()).hexdigest())
                docs.append(chunk)
                metas.append({"source_file": doc_file.name, "chunk_index": i})
            logger.info(f"  {doc_file.name} -> {len(chunks)} chunks")

        if self._collection.count() == len(ids):
            logger.info(f"Index already up to date ({len(ids)} chunks)")
            return len(ids)

        for i in range(0, len(ids), 100):
            self._collection.upsert(ids=ids[i:i+100], documents=docs[i:i+100], metadatas=metas[i:i+100])

        total = self._collection.count()
        logger.info(f"Index built: {total} chunks")
        return total
    
# Splits document text into overlapping chunks so context isn't lost at boundaries.
    def _chunk(self, filepath: Path) -> list:
        text = filepath.read_text(encoding="utf-8")
        step = settings.chunk_size - settings.chunk_overlap
        chunks = []
        start = 0
        while start < len(text):
            chunk = text[start:start + settings.chunk_size].strip()
            if chunk:
                chunks.append(chunk)
            start += step
        return chunks

    def retrieve(self, query: str, top_k: Optional[int] = None) -> list:
        if self._collection is None:
            raise RuntimeError("Index not built. Call build_index() first.")

        top_k = top_k or settings.retrieval_top_k
        results = self._collection.query(
            query_texts=[query],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        chunks = []
        for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
            chunks.append(RetrievedChunk(
                content=doc,
                source_file=meta["source_file"],
                score=round(1.0 - dist, 4),
                chunk_index=meta["chunk_index"],
            ))

        logger.info(f"Retrieved {len(chunks)} chunks for: '{query}'")
        return chunks
