from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import settings
from app.database import Base, get_db
from app.diagnostic_questions import QUESTIONS
from app.llm import client as llm_client, interactive_tutor
from app.main import app
from app.models import Skill, User
from app.sandbox import run_all_cases
from app.security import create_access_token


@pytest.fixture
def learning_client(monkeypatch):
    monkeypatch.setattr(settings, "sandbox_mode", "local")
    monkeypatch.setattr(llm_client, "is_available", lambda: False)
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)
    with session() as db:
        completed = datetime.now(timezone.utc)
        for user_id in (1, 2, 3):
            db.add(
                User(
                    user_id=user_id,
                    full_name=f"Student {user_id}",
                    email=f"student{user_id}@example.com",
                    password_hash="unused",
                    diagnostic_completed_at=None if user_id == 1 else completed,
                )
            )
        names = sorted(
            {skill for question in QUESTIONS for skill in question.tested_skills}
        )
        db.add_all(
            Skill(name=name, display_order=index) for index, name in enumerate(names)
        )
        db.commit()

    def test_database():
        with session() as db:
            yield db

    monkeypatch.setitem(app.dependency_overrides, get_db, test_database)
    with TestClient(app) as client:
        yield client
    engine.dispose()


def auth(user_id):
    return {
        "Authorization": f"Bearer {create_access_token(user_id=user_id, role='student')}"
    }


def test_diagnostic_grades_canonical_questions(learning_client):
    headers = auth(1)
    questions = learning_client.get("/api/diagnostic/questions", headers=headers).json()
    assert len(questions) == 5
    assert all(
        "cases" not in question and "reference" not in question
        for question in questions
    )
    submitted = [
        {
            "order_index": index,
            "question_id": question["id"],
            "user_answer": question["starter"],
            "type": "mcq",
            "correct_answer": question["starter"],
        }
        for index, question in enumerate(questions, 1)
    ]
    assert (
        learning_client.post(
            "/api/diagnostic", headers=headers, json={"items": submitted[:1]}
        ).status_code
        == 422
    )
    response = learning_client.post(
        "/api/diagnostic", headers=headers, json={"items": submitted}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["overall_score"] == 0
    assert all(
        item["type"] == "coding" and item["answer_kind"] == "blank"
        for item in data["items"]
    )
    saved = learning_client.get("/api/diagnostic/last", headers=headers).json()
    assert saved["diagnostic_attempt_id"] == data["diagnostic_attempt_id"]
    assert saved["items"] == data["items"]


def test_diagnostic_references_pass_private_cases(learning_client):
    for question in QUESTIONS:
        results = run_all_cases(
            slug=question.id,
            user_code=question.reference,
            cases=question.test_cases(),
            config=question.config,
        )
        assert results and all(result.passed for result in results), question.id


def test_generated_practice_can_be_run_and_submitted(learning_client):
    headers = auth(2)
    response = learning_client.post(
        "/api/problems/generate",
        headers=headers,
        json={"topic": "dictionaries", "difficulty": "easy"},
    )
    assert response.status_code == 201
    problem_id = response.json()["problem_id"]
    path = f"/api/problems/{problem_id}"
    problem = learning_client.get(path, headers=headers).json()
    assert problem["has_hidden_tests"] and len(problem["test_cases"]) == 2
    assert learning_client.get(path, headers=auth(3)).status_code == 404
    code = "from collections import Counter\n\nclass Solution:\n    def solve(self, data):\n        return dict(Counter(data))"
    run = learning_client.post(f"{path}/run", headers=headers, json={"code": code})
    assert run.status_code == 200 and run.json()["passed_count"] == 2
    result = learning_client.post(
        "/api/submissions",
        headers=headers,
        json={"problem_id": problem_id, "code": code},
    )
    assert result.status_code == 201 and result.json()["status"] == "accepted"
    assert result.json()["metrics"]["passed_count"] == 5
    assert learning_client.get(path, headers=headers).json()["user_status"] == "solved"


def test_course_available_without_ai(learning_client):
    headers = auth(2)
    assert (
        learning_client.get("/api/course/lessons", headers=headers).status_code == 200
    )
    reply = learning_client.post(
        "/api/course/ask",
        headers=headers,
        json={"question": "How does split work?", "lesson_id": "strings"},
    )
    assert reply.status_code == 200
    assert reply.json()["source"] == "lesson"
    assert "split()" in reply.json()["answer"]


def test_tutor_rejects_premature_completion(monkeypatch):
    monkeypatch.setattr(llm_client, "is_available", lambda: True)
    monkeypatch.setattr(
        llm_client,
        "call_json",
        lambda **kwargs: {
            "step_index": 6,
            "is_complete": True,
            "tutor_response": "Done",
        },
    )
    payload = interactive_tutor.TutorInput(
        problem_title="Lists", difficulty="easy", statement_md="Return the list length."
    )
    first = interactive_tutor.teach(payload)
    assert first.step_index == 1 and not first.is_complete
    payload.history = [
        interactive_tutor.TutorMessage(
            role="tutor", content="What do we return?", step_index=6
        )
    ]
    payload.student_message = "The length."
    assert interactive_tutor.teach(payload).is_complete
