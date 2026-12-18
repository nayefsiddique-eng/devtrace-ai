import json
import logging
from typing import TypeVar
import httpx
from groq import AsyncGroq
from pydantic import BaseModel

from app.core.config import get_settings

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class LLMProvider:
    """
    Configurable LLM provider abstraction supporting Groq, OpenAI-compatible, and Ollama.
    Enforces strict timeouts and Pydantic validation on structured outputs.
    """

    def __init__(self) -> None:
        self.settings = get_settings()

    def is_configured(self) -> bool:
        p = self.settings.llm_provider.lower()
        if p == "groq":
            return bool(self.settings.groq_api_key)
        if p == "openai":
            return bool(self.settings.openai_api_key)
        if p == "ollama":
            return True
        return False

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema_model: type[T],
    ) -> T | None:
        """
        Request a structured JSON completion validated against `schema_model`.
        Returns None if no LLM is configured or if the call fails, allowing
        deterministic fallback without fabricating LLM outputs.
        """
        if not self.is_configured():
            return None

        provider = self.settings.llm_provider.lower()
        raw_json: str | None = None

        try:
            if provider == "groq":
                client = AsyncGroq(api_key=self.settings.groq_api_key, timeout=20.0)
                resp = await client.chat.completions.create(
                    model=self.settings.llm_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1,
                    max_tokens=1200,
                )
                raw_json = resp.choices[0].message.content
            elif provider == "openai":
                async with httpx.AsyncClient(timeout=20.0) as client:
                    resp = await client.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={"Authorization": f"Bearer {self.settings.openai_api_key}"},
                        json={
                            "model": self.settings.llm_model,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                            "response_format": {"type": "json_object"},
                            "temperature": 0.1,
                        },
                    )
                    resp.raise_for_status()
                    raw_json = resp.json()["choices"][0]["message"]["content"]
            elif provider == "ollama":
                async with httpx.AsyncClient(timeout=25.0) as client:
                    resp = await client.post(
                        f"{self.settings.ollama_base_url}/api/chat",
                        json={
                            "model": self.settings.llm_model,
                            "messages": [
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt},
                            ],
                            "format": "json",
                            "stream": False,
                        },
                    )
                    resp.raise_for_status()
                    raw_json = resp.json()["message"]["content"]

            if raw_json:
                parsed = json.loads(raw_json)
                return schema_model.model_validate(parsed)
        except Exception as exc:
            logger.warning("LLM structured completion failed (%s): %s", provider, exc)

        return None
