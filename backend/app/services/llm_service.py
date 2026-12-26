import json

import httpx

from app.core.config import settings


class LLMError(Exception):
    pass


def chat_json(system: str, user: str, schema: dict) -> dict:
    """Pede uma resposta em JSON que obedece ao schema."""
    payload = {
        "model": settings.ollama_chat_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "format": schema,
        "options": {"temperature": 0.2},
    }
    try:
        r = httpx.post(f"{settings.ollama_base_url}/api/chat", json=payload, timeout=180)
        r.raise_for_status()
        return json.loads(r.json()["message"]["content"])
    except (httpx.HTTPError, KeyError, json.JSONDecodeError) as e:
        raise LLMError(str(e)) from e


def embed(text: str) -> list[float]:
    try:
        r = httpx.post(
            f"{settings.ollama_base_url}/api/embed",
            json={"model": settings.ollama_embed_model, "input": text},
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["embeddings"][0]
    except (httpx.HTTPError, KeyError, IndexError) as e:
        raise LLMError(str(e)) from e