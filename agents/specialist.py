import time
from dataclasses import dataclass

from core.config import get_settings
from core.logger import get_logger
from core.llm_client import LLMClient, LLMMessage

logger = get_logger(__name__)
settings = get_settings()

# Specialist Agent — the synthesizer.
# Takes the retrieved context from the Manager and generates the final grounded answer.

SYSTEM_PROMPT = """You are a technical analyst. Answer the question using only the provided context.
Write in plain, clear prose. No excessive formatting. Be specific — use exact names, numbers, and commands from the context.
If the context doesn't contain the answer, say so.
End your response with a Sources section listing which documents you used."""


@dataclass
class SpecialistResult:
    answer: str
    sources_cited: list
    documents_used: list
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float
    context_chunks_count: int


class SpecialistAgent:

    def __init__(self):
        self.llm = LLMClient()
        logger.info(f"Specialist ready | model={settings.llm_model}")

    def synthesize(self, context_packet: dict) -> SpecialistResult:
        question = context_packet["user_question"]
        chunks = context_packet["retrieved_chunks"]
        documents_used = list({c["source_file"] for c in chunks}) if chunks else []

        logger.info(f"Synthesizing | chunks={len(chunks)}")

        context = self._format_context(chunks)
        user_msg = f"Question: {question}\n\nContext:\n{context}\n\nAnswer using only the context above."

        messages = [
            LLMMessage(role="system", content=SYSTEM_PROMPT),
            LLMMessage(role="user", content=user_msg),
        ]

        logger.info(f"Calling Specialist LLM | prompt_chars={len(user_msg)}")

        start = time.monotonic()
        resp = self.llm.chat(messages=messages, max_tokens=settings.specialist_max_tokens)
        elapsed = (time.monotonic() - start) * 1000

        logger.info(f"Specialist done | {elapsed:.0f}ms | out={resp.completion_tokens} tokens")

        sources_cited = [s for s in documents_used if s in resp.content] or documents_used

        return SpecialistResult(
            answer=resp.content,
            sources_cited=sources_cited,
            documents_used=documents_used,
            prompt_tokens=resp.prompt_tokens,
            completion_tokens=resp.completion_tokens,
            latency_ms=elapsed,
            context_chunks_count=len(chunks),
        )

    def _format_context(self, chunks: list) -> str:
        if not chunks:
            return "No documents found."
        parts = []
        for i, c in enumerate(chunks, 1):
            parts.append(f"[{i}] {c['source_file']}\n{c['content']}")
        return "\n\n".join(parts)
