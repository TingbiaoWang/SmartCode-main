from contextlib import contextmanager
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import Settings, settings
from app.database import Base, get_db
from app.catalogue_expansion import EXERCISES, reference_code
from app.diagnostic_questions import QUESTIONS
from app.llm import client as llm_client, interactive_tutor
from app.main import app
from app.models import Problem, ProblemStatus, Skill, User
from app.sandbox import run_all_cases
from app.security import create_access_token
from scripts.seed_course_exercises import seed_course_exercises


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
            | {skill for exercise in EXERCISES for skill in exercise.skills}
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
    owner_problems = learning_client.get("/api/problems", headers=headers).json()
    other_problems = learning_client.get("/api/problems", headers=auth(3)).json()
    assert problem_id in {problem["problem_id"] for problem in owner_problems}
    assert problem_id not in {problem["problem_id"] for problem in other_problems}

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


@pytest.fixture
def seeded_exercises(learning_client):
    database = app.dependency_overrides[get_db]()
    try:
        db = next(database)
        assert seed_course_exercises(db) == 165
        db.commit()
        assert seed_course_exercises(db) == 0
        problems = {
            problem.slug: problem.problem_id for problem in db.scalars(select(Problem))
        }
        assert len(problems) == len(EXERCISES)
        yield problems
    finally:
        database.close()


def test_course_exercises_available_and_reference_solutions(
    learning_client, seeded_exercises
):
    headers = auth(2)
    problems = learning_client.get("/api/problems", headers=headers).json()
    assert {problem["slug"] for problem in problems} == set(seeded_exercises)

    database = app.dependency_overrides[get_db]()
    try:
        db = next(database)
        for exercise in EXERCISES:
            problem_id = seeded_exercises[exercise.slug]
            detail = learning_client.get(f"/api/problems/{problem_id}", headers=headers)
            assert detail.status_code == 200
            assert detail.json()["has_hidden_tests"]
            assert len(detail.json()["test_cases"]) == 2
            cases = db.get(Problem, problem_id).test_cases
            assert len(cases) == 5
            assert sum(case.visibility == "hidden" for case in cases) == 3
            results = run_all_cases(
                slug=exercise.slug,
                user_code=reference_code(exercise),
                cases=[
                    {
                        "case_index": index,
                        "input_blob": case.input_blob,
                        "expected_blob": case.expected_blob,
                    }
                    for index, case in enumerate(cases, 1)
                ],
            )
            assert len(results) == 5
            assert all(result.passed for result in results), (exercise.slug, results)
    finally:
        database.close()


@pytest.mark.parametrize(
    ("body", "status", "passed"),
    [
        ("return sum(int(digit) for digit in str(abs(data)))", "accepted", 2),
        ("return {}", "wrong_answer", 0),
        ("return (", "compile_error", 0),
        ("return 1 / 0", "runtime_error", 0),
        ("return 10", "wrong_answer", 1),
    ],
)
def test_run_and_ai_agree_without_gemini(
    learning_client, seeded_exercises, body, status, passed
):
    problem_id = seeded_exercises["course-digit-sum"]
    code = f"class Solution:\n    def solve(self, data):\n        {body}"
    payload = {"code": code}
    path = f"/api/problems/{problem_id}"
    plain = learning_client.post(f"{path}/run", headers=auth(2), json=payload)
    ai = learning_client.post(f"{path}/run-ai", headers=auth(2), json=payload)
    assert plain.status_code == ai.status_code == 200
    measured, reviewed = plain.json(), ai.json()
    assert measured["status"] == reviewed["status"] == status
    assert measured["passed_count"] == reviewed["passed_count"] == passed
    assert [case["predicted_output"] for case in measured["cases"]] == [
        case["predicted_output"] for case in reviewed["cases"]
    ]
    assert reviewed["score"] == 50 * passed
    assert reviewed["source"] == "heuristic" and reviewed["ai_message"]
    assert reviewed["score_edge_cases"] is None
    assert reviewed["score_code_quality"] is None
    assert reviewed["score_time_complexity"] is None


def test_solved_problem_allows_review_without_changing_score(
    learning_client, seeded_exercises, monkeypatch
):
    problem_id = seeded_exercises["course-digit-sum"]
    path = f"/api/problems/{problem_id}"
    headers = auth(2)
    code = reference_code(EXERCISES[0])
    payload = {"code": code, "language": "python"}

    # Reach the paid-hint cap before completing the exercise.
    for _ in range(5):
        hint = learning_client.post(f"{path}/hint", headers=headers, json=payload)
        assert hint.status_code == 200
    preview = learning_client.get(f"{path}/hint/preview", headers=headers).json()
    assert preview["cap_reached"] and preview["total_cost_so_far"] == 25

    submission = learning_client.post(
        "/api/submissions", headers=headers, json={**payload, "problem_id": problem_id}
    )
    assert submission.status_code == 201
    assert submission.json()["status"] == "accepted"
    assert submission.json()["score"] == submission.json()["best_score"] == 75
    before = learning_client.get(f"{path}/my-attempt", headers=headers).json()
    history = learning_client.get(f"{path}/my-submissions", headers=headers).json()
    skills = learning_client.get("/api/me/skills", headers=headers).json()

    # Completed problems retain the historic hint tally, but allow free review hints.
    preview = learning_client.get(f"{path}/hint/preview", headers=headers).json()
    assert preview["review_mode"] and not preview["cap_reached"]
    assert preview["next_cost_points"] == 0
    monkeypatch.setattr(llm_client, "is_available", lambda: True)

    def review_hint(**kwargs):
        assert "already solved this problem" in kwargs["user"]
        return {"hint_text_md": "Review why the digit sum handles negative inputs."}

    monkeypatch.setattr(llm_client, "call_json", review_hint)
    for _ in range(2):
        hint = learning_client.post(f"{path}/hint", headers=headers, json=payload)
        assert hint.status_code == 200
        assert hint.json()["source"] == "llm"
        assert hint.json()["cost_points"] == 0
        assert hint.json()["total_hints_used"] == 5
        assert hint.json()["total_cost_points"] == 25

    def ai_review(**kwargs):
        return {
            "cases": [
                {"case_index": index, "passed": True, "explanation_md": "Reviewed."}
                for index in (1, 2)
            ],
            "score_edge_cases": 90,
            "score_code_quality": 90,
            "score_time_complexity": 90,
            "summary_md": "The code handles the visible examples.",
        }

    monkeypatch.setattr(llm_client, "call_json", ai_review)
    plain = learning_client.post(f"{path}/run", headers=headers, json=payload)
    ai = learning_client.post(f"{path}/run-ai", headers=headers, json=payload)
    assert plain.status_code == ai.status_code == 200
    assert plain.json()["all_passed"] and ai.json()["all_passed"]
    assert ai.json()["source"] == "llm"

    # A failed review run must not create a scored attempt.
    monkeypatch.setattr(llm_client, "is_available", lambda: False)
    failed = learning_client.post(
        f"{path}/run-ai",
        headers=headers,
        json={"code": "class Solution:\n    def solve(self, data):\n        return {}"},
    )
    assert failed.status_code == 200 and not failed.json()["all_passed"]

    monkeypatch.setattr(llm_client, "is_available", lambda: True)
    monkeypatch.setattr(
        llm_client,
        "call_json",
        lambda **kwargs: {
            "tutor_response": "Explain how absolute value works.",
            "step_index": 1,
            "is_complete": False,
        },
    )
    tutor = learning_client.post(f"{path}/ai-tutor/turn", headers=headers, json={})
    assert tutor.status_code == 200 and tutor.json()["source"] == "llm"

    assert learning_client.get(f"{path}/my-attempt", headers=headers).json() == before
    assert (
        learning_client.get(f"{path}/my-submissions", headers=headers).json() == history
    )
    assert learning_client.get("/api/me/skills", headers=headers).json() == skills
    assert learning_client.get(path, headers=headers).json()["user_status"] == "solved"

    # A fresh submission can improve the original score without old hint penalties.
    monkeypatch.setattr(llm_client, "is_available", lambda: False)

    def resubmit(source):
        response = learning_client.post(
            "/api/submissions",
            headers=headers,
            json={**payload, "code": source, "problem_id": problem_id},
        )
        assert response.status_code == 201
        return response.json()

    improved_code = code + "\n# improved solution"
    improved = resubmit(improved_code)
    assert improved["status"] == "accepted"
    assert improved["score"] == improved["best_score"] == 100
    assert improved["score_adjustment"]["penalty_points"] == 0

    # Equal scores choose the more recent passing code.
    best_code = code + "\n# latest best solution"
    best = resubmit(best_code)
    assert best["score"] == best["best_score"] == 100
    assert best["skills_updated"] == []
    skills_after_best = learning_client.get("/api/me/skills", headers=headers).json()

    # Use a deterministic lower quality grade with real passing Python results.
    from app.llm import submission_evaluator

    evaluate = submission_evaluator.evaluate_submission

    def lower_quality(evaluation_input):
        result = evaluate(evaluation_input)
        if result.status == "accepted":
            return result.model_copy(update={"score": 82, "score_code_quality": 40})
        return result

    monkeypatch.setattr(submission_evaluator, "evaluate_submission", lower_quality)
    lower = resubmit(code + "\n# lower quality solution")
    assert lower["status"] == "accepted" and lower["score"] == 82
    assert lower["best_score"] == 100 and lower["skills_updated"] == []
    failed = resubmit("class Solution:\n    def solve(self, data):\n        return {}")
    assert failed["status"] != "accepted" and failed["best_score"] == 100
    assert failed["skills_updated"] == []

    attempt = learning_client.get(f"{path}/my-attempt", headers=headers).json()
    assert attempt["submission"]["code"] == best_code
    assert attempt["submission"]["submission_id"] == best["submission_id"]
    assert attempt["hint_total_cost"] == 25
    submissions = learning_client.get(f"{path}/my-submissions", headers=headers).json()
    assert [s["submission_id"] for s in submissions] == [
        s["submission_id"] for s in (failed, lower, best, improved, submission.json())
    ]
    problems = learning_client.get("/api/problems", headers=headers).json()
    summary = next(p for p in problems if p["problem_id"] == problem_id)
    assert summary["user_status"] == "solved" and summary["best_score"] == 100
    feedback = learning_client.get(
        f"/api/submissions/{lower['submission_id']}", headers=headers
    ).json()
    assert feedback["score"] == 82 and feedback["best_score"] == 100
    with contextmanager(app.dependency_overrides[get_db])() as db:
        progress = db.scalar(
            select(ProblemStatus).where(
                ProblemStatus.user_id == 2, ProblemStatus.problem_id == problem_id
            )
        )
        assert progress.status == "solved"
        assert progress.best_score == 100 and progress.attempts_count == 5
    assert (
        learning_client.get("/api/me/skills", headers=headers).json()
        == skills_after_best
    )


def test_review_restores_legacy_newline_escapes():
    from app.routers.problems import _review_code

    source = (
        'class Solution:\n    def solve(self, data):\n        return "\\n".join(data)'
    )
    legacy = (
        r'class Solution:\n    def solve(self, data):\n        return "\n".join(data)'
    )
    assert _review_code(legacy) == source
    assert _review_code(source) == source
    assert _review_code(r'print("\n")') == r'print("\n")'


@pytest.mark.parametrize("verdicts", [[False, True], [True], [True, True, True]])
def test_ai_review_cannot_override_measured_results(
    learning_client, seeded_exercises, monkeypatch, verdicts
):
    monkeypatch.setattr(llm_client, "is_available", lambda: True)
    monkeypatch.setattr(
        llm_client,
        "call_json",
        lambda **kwargs: {
            "cases": [
                {"case_index": min(index, 2), "passed": passed}
                for index, passed in enumerate(verdicts, 1)
            ],
            "score_edge_cases": 90,
            "score_code_quality": 90,
            "score_time_complexity": 90,
        },
    )
    problem_id = seeded_exercises["course-digit-sum"]
    response = learning_client.post(
        f"/api/problems/{problem_id}/run-ai",
        headers=auth(2),
        json={"code": reference_code(EXERCISES[0])},
    )
    assert response.status_code == 200
    result = response.json()
    assert result["status"] == "accepted" and result["passed_count"] == 2
    assert result["source"] == "heuristic" and result["ai_message"]


def test_gemini_settings_and_connection_error(monkeypatch, tmp_path):
    import httpx

    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.chdir(tmp_path)
    assert Settings.model_config["env_file"].is_absolute()
    assert Settings.model_config["env_file"].name == ".env"
    assert Settings.model_config["env_file"].parent.name == "backend"
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash-lite")
    assert Settings().llm_model == "gemini-3.5-flash-lite"
    monkeypatch.setattr(settings, "llm_model", "gemini-2.5-flash")
    assert llm_client._thinking_config().thinking_budget == 0
    monkeypatch.setattr(settings, "llm_model", "gemini-3.5-flash-lite")
    assert llm_client._thinking_config().thinking_level == "MINIMAL"
    error = llm_client._request_error(httpx.ConnectError("private connection detail"))
    assert "Could not connect" in str(error)
    assert "private connection detail" not in str(error)
