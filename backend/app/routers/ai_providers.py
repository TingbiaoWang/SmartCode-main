"""Administrator-only provider management; credentials stay on the server."""

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from ..deps import require_admin
from ..llm import client
from ..llm.providers import (
    DEFAULT_ID,
    Provider,
    ProviderInput,
    ProviderState,
    lock,
    read_state,
    write_state,
)

router = APIRouter(
    prefix="/admin/ai-providers", tags=["admin"], dependencies=[Depends(require_admin)]
)


class ProviderDraft(ProviderInput):
    id: str | None = None


def _get(state: ProviderState, provider_id: str) -> Provider:
    try:
        return state.get(provider_id)
    except StopIteration as exc:
        raise HTTPException(404, "AI provider not found.") from exc


def _resolve(payload: ProviderDraft, state: ProviderState) -> Provider:
    existing = _get(state, payload.id) if payload.id else None
    key = payload.api_key
    if key is None and existing:
        if (
            existing.protocol == payload.protocol
            and existing.base_url == payload.base_url
        ):
            key = existing.api_key
        else:
            raise HTTPException(
                422,
                "Enter the API key again when changing the API address or protocol.",
            )
    return Provider(
        **payload.model_dump(exclude={"id", "api_key"}),
        id=payload.id or uuid4().hex,
        api_key=(key or "").strip(),
    )


@router.get("")
def providers():
    return read_state().public()


@router.post("")
def save_provider(payload: ProviderDraft):
    if payload.id == DEFAULT_ID:
        raise HTTPException(
            400, "Create a new provider to change the environment configuration."
        )
    with lock:
        state = read_state()
        provider = _resolve(payload, state)
        if not provider.name or not provider.enabled:
            raise HTTPException(422, "Enter a name, model and API key if required.")
        state.providers = [p for p in state.providers if p.id != provider.id] + [
            provider
        ]
        write_state(state)
        return state.public()


@router.post("/{provider_id}/activate")
def activate(provider_id: str):
    with lock:
        state = read_state()
        provider = _get(state, provider_id)
        if not provider.enabled and provider_id != DEFAULT_ID:
            raise HTTPException(422, "Configure the provider before activating it.")
        state.active_id = provider_id
        write_state(state)
        return state.public()


@router.delete("/{provider_id}")
def delete(provider_id: str):
    if provider_id == DEFAULT_ID:
        raise HTTPException(400, "The environment provider cannot be deleted.")
    with lock:
        state = read_state()
        _get(state, provider_id)
        state.providers = [p for p in state.providers if p.id != provider_id]
        if state.active_id == provider_id:
            state.active_id = DEFAULT_ID
        write_state(state)
        return state.public()


@router.post("/models")
def models(payload: ProviderDraft):
    provider = _resolve(payload, read_state())
    try:
        return {"models": client.list_models(provider)}
    except client.LLMError as exc:
        raise HTTPException(502, str(exc)) from exc


@router.post("/test")
def test_provider(payload: ProviderDraft):
    provider = _resolve(payload, read_state())
    try:
        response = client.call_json(
            provider=provider,
            system="Return a JSON object with the key 'ok' set to true.",
            user="Connection test",
            max_tokens=256,
        )
        if response.get("ok") is not True:
            raise client.LLMError(
                "The model did not return the expected JSON response."
            )
        return {"ok": True, "message": "Connection and JSON response verified."}
    except client.LLMError as exc:
        raise HTTPException(502, str(exc)) from exc
