import json
import re
from contextlib import contextmanager
from datetime import datetime, timezone
from random import Random

import pytest
from sqlalchemy import create_engine, select, text

from app.database import get_db, upgrade_account_schema
from app.exercises import TOPIC_SKILLS, generate_exercise
from app.llm import client as llm_client
from app.main import app
from app.models import DiagnosticAttempt, Skill, Submission, User, UserSkill
from app.sandbox import run_all_cases
from app.security import create_access_token
from .test_learning_flows import auth, learning_client


def test_course_and_exercise_use_actual_learner_profile(learning_client, monkeypatch):
    with contextmanager(app.dependency_overrides[get_db])() as db:
        db.add(
            DiagnosticAttempt(
                user_id=2,
                status="completed",
                overall_score=32,
                finished_at=datetime.now(timezone.utc),
            )
        )
        for skill in db.scalars(select(Skill)):
            db.add(
                UserSkill(
                    user_id=2,
                    skill_id=skill.skill_id,
                    score=85 if skill.name == "Algorithms" else 25,
                )
            )
        db.commit()

    captured = []

    def answer(**kwargs):
        captured.append(json.loads(kwargs["user"]))
        if "candidate" in kwargs["system"]:
            return {"candidate_index": 1, "reason": "Practice exception handling."}
        return {"answer": "Let's review this with a simple example."}

    monkeypatch.setattr(llm_client, "is_available", lambda: True)
    monkeypatch.setattr(llm_client, "call_json", answer)
    headers = auth(2)
    courses = learning_client.get("/api/course/lessons", headers=headers).json()
    assert {lesson["practice_topic"] for lesson in courses} == set(TOPIC_SKILLS)
    response = learning_client.post(
        "/api/course/ask",
        headers=headers,
        json={"question": "Explain exceptions", "lesson_id": "exceptions"},
    )
    assert response.status_code == 200 and response.json()["source"] == "llm"
    profile = captured[-1]["learner_profile"]
    assert profile["diagnostic_score"] == 32 and profile["level"] == "beginner"
    assert profile["skill_scores"]["Algorithms"] == 85
    response = learning_client.post(
        "/api/problems/generate",
        headers=headers,
        json={"topic": "exceptions", "difficulty": "auto"},
    )
    assert response.status_code == 201
    exercise = response.json()
    assert exercise["source"] == "generated-ai" and exercise["difficulty"] == "easy"
    assert exercise["title"] == captured[-1]["candidates"][1]["title"]
    assert captured[-1]["skill_scores"]["Code Quality"] == 25


@pytest.mark.parametrize(
    "topic,difficulty,body",
    [
        ("conditions", "easy", "return sum(x > {n} for x in data)"),
        (
            "conditions",
            "medium",
            "return ['below' if x < {n} else 'equal' if x == {n} else 'above' for x in data]",
        ),
        (
            "conditions",
            "hard",
            "best = current = 0\nfor x in data:\n    current = current + 1 if x > {n} else 0\n    best = max(best, current)\nreturn best",
        ),
        ("functions", "easy", "return [x * {n} for x in data]"),
        (
            "functions",
            "medium",
            "return [sum(int(d) for d in str(abs(x))) for x in data]",
        ),
        (
            "functions",
            "hard",
            "return sum(sum(int(d) for d in str(abs(x * {n}))) for x in data)",
        ),
        (
            "exceptions",
            "easy",
            "results = []\nfor value in data:\n    try:\n        results.append(int(value))\n    except ValueError:\n        results.append(None)\nreturn results",
        ),
        ("exceptions", "medium", "return [a / b if b else None for a, b in data]"),
        (
            "exceptions",
            "hard",
            "total = 0\ninvalid = []\nfor i, value in enumerate(data):\n    try:\n        total += int(value)\n    except ValueError:\n        invalid.append(i)\nreturn dict(total=total, invalid=invalid)",
        ),
        (
            "classes",
            "easy",
            "value = {n}\nfor command in data:\n    if command == 'reset':\n        value = {n}\n    else:\n        value += 1 if command == 'inc' else -1\nreturn value",
        ),
        (
            "classes",
            "medium",
            "balance = {n}\nfor command, amount in data:\n    if command == 'deposit':\n        balance += amount\n    elif amount <= balance:\n        balance -= amount\nreturn balance",
        ),
        (
            "classes",
            "hard",
            "stock = dict()\nfor command, item, amount in data:\n    if command == 'add':\n        stock[item] = stock.get(item, 0) + amount\n    elif stock.get(item, 0) >= amount:\n        stock[item] -= amount\nreturn dict((item, count) for item, count in stock.items() if count > 0)",
        ),
        (
            "algorithms",
            "easy",
            "seen = set()\nfor x in data:\n    if x in seen:\n        return x\n    seen.add(x)\nreturn None",
        ),
        (
            "algorithms",
            "medium",
            "values, target = data\nreturn values.index(target) if target in values else -1",
        ),
        (
            "algorithms",
            "hard",
            "return sum(sum(data[i:j]) == {n} for i in range(len(data)) for j in range(i+1, len(data)+1))",
        ),
    ],
)
def test_new_course_practice_reference_solutions(topic, difficulty, body):
    exercise = generate_exercise(topic, difficulty, Random(5))
    number = re.search(r"-?\d+", exercise.title)
    body = body.replace("{n}", number.group() if number else "0")
    code = "class Solution:\n    def solve(self, data):\n" + "\n".join(
        "        " + line for line in body.splitlines()
    )
    results = run_all_cases(
        slug="generated-test",
        user_code=code,
        cases=[
            {"case_index": i, "input_blob": source, "expected_blob": expected}
            for i, (source, expected) in enumerate(exercise.cases, 1)
        ],
    )
    assert len(results) == 5 and all(result.passed for result in results), (
        topic,
        difficulty,
        results,
    )


def test_learning_insights_are_specific_to_student(learning_client):
    problem = learning_client.post(
        "/api/problems/generate",
        headers=auth(2),
        json={"topic": "lists", "difficulty": "easy"},
    ).json()
    with contextmanager(app.dependency_overrides[get_db])() as db:
        for user_id, error in (
            (2, "runtime_error"),
            (2, "runtime_error"),
            (2, "compile_error"),
            (2, "accepted"),
            (3, "wrong_answer"),
        ):
            db.add(
                Submission(
                    user_id=user_id,
                    problem_id=problem["problem_id"],
                    language="python",
                    kind="submit",
                    code="pass",
                    status=error,
                    score=0,
                )
            )
        db.commit()
    result = learning_client.get("/api/me/learning-insights", headers=auth(2))
    assert result.status_code == 200
    data = result.json()
    assert data["recent_attempts"] == 4
    assert {row["error_type"]: row["count"] for row in data["mistakes"]} == {
        "compile_error": 1,
        "runtime_error": 2,
        "wrong_answer": 0,
        "time_limit": 0,
    }
    assert data["recommended_lessons"][0]["lesson_id"] == "exceptions"
    assert len(data["recommended_lessons"]) == 3


def test_admin_account_lifecycle(learning_client):
    with contextmanager(app.dependency_overrides[get_db])() as db:
        db.add(
            User(
                user_id=4,
                full_name="Administrator",
                email="admin@example.com",
                password_hash="unused",
                role="admin",
            )
        )
        db.commit()
    headers = {
        "Authorization": f"Bearer {create_access_token(user_id=4, role='admin')}"
    }
    payload = {
        "full_name": "New Student",
        "email": "new@example.com",
        "password": "StrongTest123",
        "role": "student",
    }
    assert (
        learning_client.post(
            "/api/admin/users", headers=auth(2), json=payload
        ).status_code
        == 403
    )
    response = learning_client.post("/api/admin/users", headers=headers, json=payload)
    assert response.status_code == 201 and response.json()["is_active"]
    user_id = response.json()["user_id"]
    assert (
        learning_client.post(
            "/api/admin/users", headers=headers, json=payload
        ).status_code
        == 409
    )
    credentials = {"email": payload["email"], "password": payload["password"]}
    login = learning_client.post("/api/auth/login", json=credentials)
    assert login.status_code == 200
    old_headers = {"Authorization": "Bearer " + login.json()["access_token"]}
    path = f"/api/admin/users/{user_id}"
    update = {
        "full_name": "Updated Student",
        "email": "updated@example.com",
        "role": "student",
        "is_active": False,
    }
    assert (
        learning_client.put(path, headers=headers, json=update).json()["is_active"]
        is False
    )
    assert learning_client.get("/api/auth/me", headers=old_headers).status_code == 401
    assert (
        learning_client.post(
            "/api/auth/login",
            json={"email": update["email"], "password": payload["password"]},
        ).status_code
        == 401
    )
    update["is_active"] = True
    update["password"] = "ResetStrong456"
    assert (
        learning_client.put(path, headers=headers, json=update).json()["full_name"]
        == "Updated Student"
    )
    assert (
        learning_client.post(
            "/api/auth/login",
            json={"email": update["email"], "password": payload["password"]},
        ).status_code
        == 401
    )
    login = learning_client.post(
        "/api/auth/login",
        json={"email": update["email"], "password": update["password"]},
    )
    assert login.status_code == 200
    assert learning_client.get("/api/auth/me", headers=old_headers).status_code == 401
    assert (
        learning_client.get(path, headers=headers).json()["user"]["email"]
        == update["email"]
    )
    assert (
        learning_client.put(
            "/api/admin/users/4",
            headers=headers,
            json={
                "full_name": "Administrator",
                "email": "admin@example.com",
                "role": "admin",
                "is_active": False,
            },
        ).status_code
        == 400
    )


def test_existing_account_schema_upgrade_preserves_rows():
    engine = create_engine("sqlite://")
    with engine.begin() as db:
        db.execute(
            text(
                "CREATE TABLE users (user_id INTEGER PRIMARY KEY, full_name VARCHAR(100))"
            )
        )
        db.execute(text("INSERT INTO users VALUES (1, 'Existing user')"))
    upgrade_account_schema(engine)
    upgrade_account_schema(engine)
    with engine.connect() as db:
        assert db.execute(
            text("SELECT full_name, is_active, token_version FROM users")
        ).one() == ("Existing user", 1, 0)
    engine.dispose()
