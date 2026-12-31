"""Common JSON and streaming interface for the active AI provider."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Iterator

import httpx
from google import genai
from google.genai import errors as genai_errors
from google.genai import types as genai_types

from ..config import settings
from .providers import GEMINI_URL, Provider, active_provider

log = logging.getLogger("ai_tutor.llm")


class LLMError(RuntimeError):
    """Raised when an LLM call fails for any reason (no key, network, bad JSON)."""


def _request_error(exc: Exception) -> LLMError:
    if isinstance(exc, (genai_errors.APIError, httpx.HTTPStatusError)):
        code = (
            exc.code
            if isinstance(exc, genai_errors.APIError)
            else exc.response.status_code
        )
        detail = exc.message if isinstance(exc, genai_errors.APIError) else ""
        messages = {
            400: "The AI provider rejected the model or request configuration.",
            401: "AI authentication failed. Check the API key.",
            403: "AI access was denied. Check the API key and permissions.",
            404: "The AI endpoint or model is unavailable. Check the API URL and model.",
            429: "AI rate limit or quota reached. Try again later.",
        }
        message = messages.get(code, "The AI service is temporarily unavailable.")
        if code == 400 and "location is not supported" in (detail or "").lower():
            message = "Gemini API is unavailable in the server's network region."
    elif isinstance(exc, (httpx.TimeoutException, TimeoutError)):
        message = "AI request timed out. Try again or check your network."
    elif isinstance(exc, (httpx.TransportError, OSError)):
        message = "Could not connect to the AI provider. Check the API URL and network."
    else:
        message = "The AI provider could not complete the request. Try again."
    log.warning("%s (%s)", message, type(exc).__name__)
    return LLMError(message)


def _gemini_client(provider: Provider) -> genai.Client:
    if not provider.api_key:
        raise LLMError("Enter a Gemini API key.")
    return genai.Client(
        api_key=provider.api_key,
        http_options=genai_types.HttpOptions(
            base_url=provider.base_url if provider.base_url != GEMINI_URL else None,
            timeout=settings.llm_timeout_seconds * 1000,
            retry_options=genai_types.HttpRetryOptions(
                attempts=settings.llm_retry_attempts,
                http_status_codes=[429, 500, 502, 503, 504],
            ),
        ),
    )


def is_available() -> bool:
    try:
        return active_provider().enabled
    except (OSError, ValueError, StopIteration):
        log.warning("Could not read AI provider configuration.")
        return False


def _thinking_config(model: str | None = None) -> genai_types.ThinkingConfig | None:
    model = (model or settings.llm_model).lower()
    if model.startswith("gemini-2.5-flash"):
        return genai_types.ThinkingConfig(thinking_budget=0)
    if model.startswith("gemini-3") and "flash" in model:
        return genai_types.ThinkingConfig(thinking_level="MINIMAL")
    return None


def _openai_client(provider: Provider) -> httpx.Client:
    headers = (
        {"Authorization": f"Bearer {provider.api_key}"} if provider.api_key else {}
    )
    return httpx.Client(
        headers=headers, timeout=settings.llm_timeout_seconds, follow_redirects=False
    )


def _openai_body(
    provider: Provider,
    system: str,
    user: str,
    max_tokens: int | None,
    stream: bool = False,
) -> dict:
    return {
        "model": provider.model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens or settings.llm_max_tokens,
        "stream": stream,
    }


def _use_completion_tokens(response: httpx.Response, body: dict) -> bool:
    # Some providers require the newer token-limit parameter.
    if (
        response.status_code == 400
        and "max_tokens" in response.text
        and "max_completion_tokens" in response.text
    ):
        body["max_completion_tokens"] = body.pop("max_tokens")
        return True
    return False


def _openai_json(
    provider: Provider, system: str, user: str, max_tokens: int | None
) -> str:
    body = _openai_body(
        provider, system + "\nReturn only a valid JSON object.", user, max_tokens
    )
    url = provider.base_url + "/chat/completions"
    with _openai_client(provider) as client:
        response = client.post(url, json=body)
        if _use_completion_tokens(response, body):
            response = client.post(url, json=body)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"] or ""


def _openai_stream(
    provider: Provider, system: str, user: str, max_tokens: int | None
) -> Iterator[str]:
    body = _openai_body(provider, system, user, max_tokens, stream=True)
    url = provider.base_url + "/chat/completions"
    with _openai_client(provider) as client:
        for attempt in range(2):
            with client.stream("POST", url, json=body) as response:
                if response.status_code == 400 and attempt == 0:
                    response.read()
                    if _use_completion_tokens(response, body):
                        continue
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        return
                    event = json.loads(data)
                    if event.get("error"):
                        raise LLMError("The AI provider interrupted the response.")
                    for choice in event.get("choices", []):
                        content = choice.get("delta", {}).get("content")
                        if content:
                            yield content
                return


def list_models(provider: Provider) -> list[str]:
    try:
        if provider.protocol == "gemini":
            with _gemini_client(provider) as client:
                names = [
                    model.name.removeprefix("models/")
                    for model in client.models.list()
                    if model.name
                    and "generateContent" in (model.supported_actions or [])
                ]
        else:
            with _openai_client(provider) as client:
                response = client.get(provider.base_url + "/models")
                response.raise_for_status()
                names = [
                    model["id"]
                    for model in response.json()["data"]
                    if isinstance(model.get("id"), str)
                ]
        return sorted(set(names))
    except LLMError:
        raise
    except Exception as exc:
        raise _request_error(exc) from exc


def call_json(
    *,
    system: str,
    user: str,
    max_tokens: int | None = None,
    provider: Provider | None = None,
) -> dict[str, Any]:
    """Send a prompt and return parsed JSON.

    We ask Gemini to respond in `application/json` mode, which is enforced by
    the API. If the response still isn't valid JSON for some reason, we walk
    the text looking for a balanced object.
    """
    try:
        provider = provider or active_provider()
        if not provider.enabled:
            raise LLMError(
                "AI is not configured. Select a model and enter its API key if required."
            )
        if provider.protocol == "openai":
            text = _openai_json(provider, system, user, max_tokens)
        else:
            config = genai_types.GenerateContentConfig(
                system_instruction=system,
                response_mime_type="application/json",
                max_output_tokens=max_tokens or settings.llm_max_tokens,
                temperature=0.4,
                thinking_config=_thinking_config(provider.model),
            )
            with _gemini_client(provider) as client:
                response = client.models.generate_content(
                    model=provider.model, contents=user, config=config
                )
                text = response.text or ""
    except LLMError:
        raise
    except Exception as exc:
        raise _request_error(exc) from exc

    if not isinstance(text, str) or not text.strip():
        raise LLMError("LLM returned an empty response.")

    return _extract_first_json_object(text.strip())


def call_text_stream(
    *,
    system: str,
    user: str,
    max_tokens: int | None = None,
    temperature: float = 0.6,
) -> Iterator[str]:
    """Stream a text response from the active provider, chunk by chunk.

    Yields successive `str` chunks as soon as the model produces them. The full
    response is the concatenation of all chunks. Used for the "watch the AI
    solve" feature where we want the student to see the model think in real time.
    """
    try:
        provider = active_provider()
        if not provider.enabled:
            raise LLMError("AI is not configured.")
        if provider.protocol == "openai":
            yield from _openai_stream(provider, system, user, max_tokens)
        else:
            config = genai_types.GenerateContentConfig(
                system_instruction=system,
                max_output_tokens=max_tokens or settings.llm_max_tokens,
                temperature=temperature,
                thinking_config=_thinking_config(provider.model),
            )
            with _gemini_client(provider) as client:
                for chunk in client.models.generate_content_stream(
                    model=provider.model, contents=user, config=config
                ):
                    if chunk.text:
                        yield chunk.text
    except LLMError:
        raise
    except Exception as exc:
        raise _request_error(exc) from exc


def _extract_first_json_object(text: str) -> dict[str, Any]:
    """Return the first balanced `{...}` block parsed as JSON."""
    # Fast path: try the whole thing.
    try:
        result = json.loads(text)
        if isinstance(result, dict):
            return result
    except json.JSONDecodeError:
        pass

    # Strip code fences and try again.
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fenced:
        try:
            result = json.loads(fenced.group(1))
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError:
            pass

    # Last resort: brace-walker that finds the first balanced object.
    start = text.find("{")
    while start != -1:
        depth = 0
        in_string = False
        escape = False
        for i in range(start, len(text)):
            ch = text[i]
            if escape:
                escape = False
                continue
            if ch == "\\":
                escape = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    candidate = text[start : i + 1]
                    try:
                        result = json.loads(candidate)
                        if isinstance(result, dict):
                            return result
                    except json.JSONDecodeError:
                        break  # try the next opening brace
        start = text.find("{", start + 1)

    raise LLMError(
        "The AI provider returned an invalid structured response. Try again."
    )
