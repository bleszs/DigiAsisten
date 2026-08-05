"""Streaming jawaban dari model Ollama yang berjalan lokal."""

import asyncio
import json
from collections.abc import AsyncIterator
from dataclasses import dataclass, field

import httpx

from app.config import get_settings
from app.rag.prompt_builder import load_system_prompt

_generation_gate = asyncio.Semaphore(max(1, get_settings().max_concurrent_generations))


@dataclass
class AnswerResult:
    text: str = ""
    usage: dict = field(default_factory=dict)


async def stream_answer(
    user_message: str,
    result: AnswerResult,
    image_base64: str | None = None,
) -> AsyncIterator[str]:
    settings = get_settings()
    user_payload: dict = {"role": "user", "content": user_message}
    if image_base64:
        user_payload["images"] = [image_base64]
    active_model = settings.vision_model_id if image_base64 else settings.model_id

    payload = {
        "model": active_model,
        "messages": [
            {"role": "system", "content": load_system_prompt()},
            user_payload,
        ],
        "stream": True,
        "think": False,
        "keep_alive": settings.ollama_keep_alive,
        "options": {
            "temperature": 0.1,
            "num_predict": settings.max_answer_tokens,
            "num_ctx": settings.ollama_context_tokens,
        },
    }

    await _generation_gate.acquire()
    try:
        async with (
            httpx.AsyncClient(timeout=httpx.Timeout(240, connect=10)) as client,
            client.stream(
                "POST",
                f"{settings.ollama_base_url.rstrip('/')}/api/chat",
                json=payload,
            ) as response,
        ):
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line:
                    continue
                data = json.loads(line)
                text = (data.get("message") or {}).get("content") or ""
                if text:
                    result.text += text
                    yield text
                if data.get("done"):
                    result.usage = {
                        "provider": "ollama-local",
                        "model": active_model,
                        "input_tokens": data.get("prompt_eval_count"),
                        "output_tokens": data.get("eval_count"),
                        "total_duration_ns": data.get("total_duration"),
                    }
    except (httpx.HTTPError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            "Model AI lokal belum siap. Pastikan Ollama aktif dan model "
            f"'{active_model}' sudah diunduh."
        ) from exc
    finally:
        _generation_gate.release()


async def warm_model() -> None:
    """Muat model teks dan vision ke memori di background saat aplikasi mulai."""
    settings = get_settings()
    models = [settings.model_id]
    if settings.warm_vision_on_startup and settings.vision_model_id not in models:
        models.append(settings.vision_model_id)
    async with httpx.AsyncClient(timeout=httpx.Timeout(240, connect=5)) as client:
        for model in models:
            await _generation_gate.acquire()
            try:
                response = await client.post(
                    f"{settings.ollama_base_url.rstrip('/')}/api/chat",
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": "Jawab: siap"}],
                        "stream": False,
                        "think": False,
                        "keep_alive": settings.ollama_keep_alive,
                        "options": {"num_predict": 2, "num_ctx": 2048},
                    },
                )
                response.raise_for_status()
            finally:
                _generation_gate.release()
