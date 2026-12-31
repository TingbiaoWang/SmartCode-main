from contextlib import contextmanager
import json

import httpx

from app.config import settings
from app.database import get_db
from app.llm import client as llm_client
from app.llm.providers import active_provider, read_state
from app.main import app
from app.models import User
from .test_learning_flows import auth, learning_client

is_available = llm_client.is_available


def test_admin_provider_switch_and_ai_requests(learning_client, monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "ai_providers_file", tmp_path / "providers.json")
    monkeypatch.setattr(settings, "google_api_key", "environment-key")
    monkeypatch.setattr(llm_client, "is_available", is_available)
    with contextmanager(app.dependency_overrides[get_db])() as db:
        db.get(User, 1).role = "admin"
        db.commit()

    requests = []

    def handle(request):
        requests.append(request)
        if request.method == "GET":
            return httpx.Response(
                200, json={"data": [{"id": "tutor-a"}, {"id": "tutor-b"}]}
            )
        body = json.loads(request.content)
        if body["stream"]:
            return httpx.Response(
                200,
                text='data: {"choices":[{"delta":{"content":"Hello"}}]}\n\ndata: [DONE]\n\n',
            )
        content = (
            {"ok": True}
            if body["messages"][1]["content"] == "Connection test"
            else {"answer": "Python uses indentation."}
        )
        return httpx.Response(
            200, json={"choices": [{"message": {"content": json.dumps(content)}}]}
        )

    def mock_client(provider):
        return httpx.Client(
            transport=httpx.MockTransport(handle),
            headers={"Authorization": f"Bearer {provider.api_key}"},
        )

    monkeypatch.setattr(llm_client, "_openai_client", mock_client)
    prefix = "/api/admin/ai-providers"
    headers = auth(1)
    draft = {
        "name": "Local tutor",
        "protocol": "openai",
        "base_url": "http://localhost:9000/v1",
        "model": "tutor-a",
        "api_key": "test-key",
    }
    assert learning_client.get(prefix, headers=auth(2)).status_code == 403
    assert learning_client.post(prefix, json=draft, headers=auth(2)).status_code == 403
    default = learning_client.get(prefix, headers=headers)
    assert default.json()["active_id"] == "environment"
    assert "environment-key" not in default.text
    models = learning_client.post(prefix + "/models", json=draft, headers=headers)
    assert models.json() == {"models": ["tutor-a", "tutor-b"]}
    assert learning_client.post(prefix + "/test", json=draft, headers=headers).json()[
        "ok"
    ]
    saved = learning_client.post(prefix, json=draft, headers=headers)
    assert saved.status_code == 200
    assert "test-key" not in saved.text
    provider_id = saved.json()["providers"][1]["id"]
    assert (
        learning_client.post(
            prefix + f"/{provider_id}/activate", headers=headers
        ).json()["active_id"]
        == provider_id
    )
    assert read_state().active_id == provider_id
    assert active_provider().model == "tutor-a"
    answer = learning_client.post(
        "/api/course/ask",
        headers=auth(2),
        json={"question": "How does indentation work?"},
    )
    assert answer.json() == {"answer": "Python uses indentation.", "source": "llm"}
    assert requests[-1].url.path == "/v1/chat/completions"
    assert requests[-1].headers["Authorization"] == "Bearer test-key"
    assert "".join(llm_client.call_text_stream(system="Tutor", user="Hello")) == "Hello"
    updated = dict(draft, id=provider_id, model="tutor-b", api_key=None)
    assert (
        learning_client.post(prefix, json=updated, headers=headers).status_code == 200
    )
    assert (
        active_provider().model == "tutor-b" and active_provider().api_key == "test-key"
    )
    assert (
        learning_client.post(
            prefix, json=dict(updated, base_url="http://other/v1"), headers=headers
        ).status_code
        == 422
    )
    response = learning_client.delete(prefix + f"/{provider_id}", headers=headers)
    assert response.json()["active_id"] == "environment"
    assert active_provider().api_key == "environment-key"
