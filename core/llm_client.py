import time
from dataclasses import dataclass
from typing import Optional

from openai import OpenAI

from core.config import get_settings
from core.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Wraps Groq API calls. Uses openai SDK pointed at Groq's base URL since Groq is OpenAI-compatible.
# Usage: client = LLMClient(); response = client.chat(messages)
@dataclass
class LLMMessage:
    role: str
    content: str


@dataclass
class LLMResponse:
    content: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float


class LLMClient:
    def __init__(self):
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY not set in .env — get a free key at console.groq.com")
        self._client = OpenAI(api_key=settings.groq_api_key, base_url="https://api.groq.com/openai/v1")
        logger.info(f"LLMClient ready | model={settings.llm_model}")

    def chat(self, messages: list, max_tokens: Optional[int] = None, temperature: Optional[float] = None) -> LLMResponse:
        max_tokens = max_tokens or settings.specialist_max_tokens
        temperature = temperature if temperature is not None else settings.llm_temperature

        start = time.monotonic()
        try:
            resp = self._client.chat.completions.create(
                model=settings.llm_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return LLMResponse(
                content=resp.choices[0].message.content,
                model=resp.model,
                prompt_tokens=resp.usage.prompt_tokens,
                completion_tokens=resp.usage.completion_tokens,
                latency_ms=(time.monotonic() - start) * 1000,
            )
        except Exception as e:
            logger.error(f"LLM call failed: {e}", exc_info=True)
            raise
