"""Server-side AI provider configuration. The environment remains the default."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, Field, field_validator

from ..config import settings

DEFAULT_ID = "environment"
GEMINI_URL = "https://generativelanguage.googleapis.com"
lock = RLock()


class ProviderInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    protocol: Literal["gemini", "openai"]
    base_url: str = Field(min_length=1, max_length=1000)
    model: str = Field(default="", max_length=200)
    api_key: str | None = Field(default=None, max_length=4096, repr=False)

    @field_validator("name", "model")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("base_url")
    @classmethod
    def validate_url(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        url = urlsplit(value)
        if (
            url.scheme not in ("http", "https")
            or not url.hostname
            or url.username is not None
            or url.password is not None
            or url.query
            or url.fragment
        ):
            raise ValueError(
                "Enter an HTTP(S) API base URL without credentials, query or fragment."
            )
        return value


class Provider(ProviderInput):
    id: str
    api_key: str = Field(default="", repr=False)

    @property
    def enabled(self) -> bool:
        return bool(self.model and (self.api_key or self.protocol == "openai"))

    def public(self) -> dict:
        return {
            **self.model_dump(exclude={"api_key"}),
            "has_api_key": bool(self.api_key),
            "enabled": self.enabled,
        }


class ProviderState(BaseModel):
    active_id: str = DEFAULT_ID
    providers: list[Provider] = Field(default_factory=list)

    def get(self, provider_id: str) -> Provider:
        if provider_id == DEFAULT_ID:
            return environment_provider()
        return next(
            provider for provider in self.providers if provider.id == provider_id
        )

    def public(self) -> dict:
        return {
            "active_id": self.active_id,
            "providers": [
                environment_provider().public(),
                *[p.public() for p in self.providers],
            ],
        }


def environment_provider() -> Provider:
    return Provider(
        id=DEFAULT_ID,
        name="Gemini (.env)",
        protocol="gemini",
        base_url=GEMINI_URL,
        model=settings.llm_model,
        api_key=settings.google_api_key.strip(),
    )


def read_state() -> ProviderState:
    with lock:
        try:
            return ProviderState.model_validate_json(
                settings.ai_providers_file.read_text(encoding="utf-8")
            )
        except FileNotFoundError:
            return ProviderState()


def active_provider() -> Provider:
    state = read_state()
    return state.get(state.active_id)


def write_state(state: ProviderState) -> None:
    """Replace the configuration atomically so readers see a complete snapshot."""
    path = settings.ai_providers_file
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    with lock:
        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                prefix=".ai-providers-",
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary = Path(file.name)
                json.dump(state.model_dump(), file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
