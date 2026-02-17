import json
import time
import httpx

from core.config import get_settings
from core.logger import get_logger
from core.llm_client import LLMClient, LLMMessage

logger = get_logger(__name__)
settings = get_settings()

# Manager Agent — the orchestrator.
# Asks Groq whether retrieval is needed, calls MCP server, and packages context for the Specialist.

SYSTEM_PROMPT = """You are an orchestrator. Decide if the user's question needs a knowledge base search.

The knowledge base has documents about: system overview, MCP server, agents design, setup/config, and project structure.

Reply with JSON only:
{
  "needs_retrieval": true,
  "queries": ["query 1", "query 2"],
  "reasoning": "one line why"
}

Use 1-3 specific queries. Set needs_retrieval to false only for greetings or unrelated questions."""


class ManagerAgent:

    def __init__(self):
        self.llm = LLMClient()
        self.http = httpx.Client(base_url=settings.mcp_server_url, timeout=30.0)
        logger.info(f"Manager ready | mcp={settings.mcp_server_url}")

    def decide_and_retrieve(self, question: str) -> dict:
        logger.info(f"Question: '{question}'")

        decision = self._decide(question)
        logger.info(f"Decision: needs_retrieval={decision['needs_retrieval']} | queries={decision['queries']}")

        chunks = []
        queries_used = []

        if decision["needs_retrieval"]:
            for query in decision["queries"]:
                chunks.extend(self._retrieve(query))
                queries_used.append(query)
            chunks = self._deduplicate(chunks)
            logger.info(f"Retrieved {len(chunks)} unique chunks from {len({c['source_file'] for c in chunks})} docs")

        return {
            "user_question": question,
            "needs_retrieval": decision["needs_retrieval"],
            "retrieved_chunks": chunks,
            "queries_used": queries_used,
            "manager_reasoning": decision["reasoning"],
        }

# LLM decides whether to search the knowledge base and what queries to use.

    def _decide(self, question: str) -> dict:
        messages = [
            LLMMessage(role="system", content=SYSTEM_PROMPT),
            LLMMessage(role="user", content=f"Question: {question}"),
        ]
        start = time.monotonic()
        resp = self.llm.chat(messages=messages, max_tokens=settings.manager_max_tokens, temperature=0.1)
        logger.info(f"Manager LLM: {(time.monotonic()-start)*1000:.0f}ms")

        try:
            raw = resp.content.strip().strip("```json").strip("```").strip()
            decision = json.loads(raw)
            if isinstance(decision.get("queries"), str):
                decision["queries"] = [decision["queries"]]
            return decision
        except Exception:
            logger.warning("Could not parse decision JSON, falling back to retrieve")
            return {"needs_retrieval": True, "queries": [question], "reasoning": "fallback"}

# Calls the MCP server over HTTP and returns the retrieved chunks.
    def _retrieve(self, query: str) -> list:
        start = time.monotonic()
        try:
            resp = self.http.post("/mcp/v1/invoke", json={
                "tool": "document_retriever",
                "input": {"query": query, "top_k": settings.retrieval_top_k},
            })
            resp.raise_for_status()
        except httpx.ConnectError:
            raise ConnectionError(
                f"Cannot connect to MCP server at {settings.mcp_server_url}. "
                "Run: uvicorn mcp_server.main:app --port 8000"
            )
        except httpx.HTTPStatusError as e:
            raise RuntimeError(f"MCP server error {e.response.status_code}: {e.response.text}")

        data = resp.json()
        logger.info(f"MCP call | '{query}' | {data.get('total_chunks_returned',0)} chunks | {(time.monotonic()-start)*1000:.0f}ms")
        return [{"content": c["content"], "source_file": c["source_file"], "score": c["score"], "chunk_index": c["chunk_index"]} for c in data.get("result", [])]

# Multiple queries can return the same chunk. Keep the highest-scored copy.
    def _deduplicate(self, chunks: list) -> list:
        seen = {}
        for c in chunks:
            key = (c["source_file"], c["chunk_index"])
            if key not in seen or c["score"] > seen[key]["score"]:
                seen[key] = c
        return sorted(seen.values(), key=lambda c: c["score"], reverse=True)

    def close(self):
        self.http.close()
