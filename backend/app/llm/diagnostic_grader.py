"""Grade diagnostic answers against server-owned examples and private tests."""

import ast
import json
import logging
from typing import Literal

from pydantic import BaseModel, Field

from ..diagnostic_questions import QUESTIONS
from ..sandbox import run_all_cases
from . import client as llm_client

log = logging.getLogger(__name__)


class DiagnosticItemInput(BaseModel):
    order_index: int
    skill: str
    tested_skills: list[str] = Field(default_factory=list)
    type: Literal["mcq", "coding"]
    question: str
    user_answer: str
    correct_answer: str | None = None


class DiagnosticItemResult(BaseModel):
    order_index: int
    is_correct: bool
    score: int
    per_skill_scores: dict[str, int] = Field(default_factory=dict)
    answer_kind: Literal["code", "pseudo_english", "blank"] = "code"
    explanation_md: str
    correct_answer: str | None = None


class DiagnosticResult(BaseModel):
    items: list[DiagnosticItemResult]
    skill_scores: dict[str, int]
    overall_score: int
    summary_md: str
    weak_skills: list[str]
    source: Literal["llm", "heuristic"]


def classify_answer(answer: str) -> Literal["code", "pseudo_english", "blank"]:
    answer = answer.strip()
    if not answer:
        return "blank"
    try:
        tree = ast.parse(answer)
    except SyntaxError:
        return (
            "code"
            if answer.startswith(("def ", "class ", "import ", "from "))
            else "pseudo_english"
        )
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)]
    if not functions:
        if all(
            isinstance(node, ast.Pass)
            or isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            for node in tree.body
        ):
            return "blank"
        return "pseudo_english"
    for function in functions:
        for statement in function.body:
            if isinstance(statement, ast.Pass):
                continue
            if isinstance(statement, ast.Expr) and isinstance(
                statement.value, ast.Constant
            ):
                continue
            return "code"
    return "blank"


def _score_skills(
    item: DiagnosticItemInput, score: int, answer_kind: str
) -> dict[str, int]:
    return {
        skill: (
            0 if answer_kind == "pseudo_english" and skill == "Code Quality" else score
        )
        for skill in (item.tested_skills or [item.skill])
    }


def _grade_item(item: DiagnosticItemInput) -> DiagnosticItemResult:
    kind = classify_answer(item.user_answer)
    score = 0
    correct = False
    explanation = "No implementation submitted."
    if item.type == "mcq":
        correct = (
            bool(item.user_answer.strip())
            and item.user_answer.strip() == (item.correct_answer or "").strip()
        )
        kind = "code" if item.user_answer.strip() else "blank"
        score = 100 if correct else 0
        explanation = "Correct." if correct else "Incorrect."
    elif kind == "pseudo_english":
        explanation = (
            "A conceptual answer requires AI review. Automatic tests cannot verify it."
        )
    elif kind == "code":
        question = QUESTIONS[item.order_index - 1]
        results = run_all_cases(
            slug=question.id,
            user_code=item.user_answer,
            cases=question.test_cases(),
            config=question.config,
        )
        passed = sum(result.passed for result in results)
        score = round(100 * passed / len(results))
        correct = passed == len(results)
        explanation = f"Passed {passed} of {len(results)} diagnostic tests."
        error = next((result.error for result in results if result.error), None)
        if error:
            explanation += f" First error: {error[:200]}"

    return DiagnosticItemResult(
        order_index=item.order_index,
        is_correct=correct,
        score=score,
        per_skill_scores=_score_skills(item, score, kind),
        answer_kind=kind,
        explanation_md=explanation,
        correct_answer=item.correct_answer,
    )


def _add_ai_feedback(
    inputs: list[DiagnosticItemInput], results: list[DiagnosticItemResult]
) -> bool:
    if not llm_client.is_available() or all(
        result.answer_kind == "blank" for result in results
    ):
        return False
    system = """You teach Python. Explain each student's answer using the supplied test
results as the authoritative verdict. Do not change correctness or the score of executable
code. For a conceptual answer only, assign 0-40 points for substantive understanding.
Provide specific feedback about syntax, edge cases, clarity and algorithmic complexity.
Return JSON: {"items": [{"order_index": 1, "explanation": "...", "conceptual_score": 0}]}."""
    payload = [
        {
            "order_index": item.order_index,
            "question": item.question,
            "student_answer": item.user_answer,
            "reference_answer": item.correct_answer,
            "tested_skills": item.tested_skills,
            "answer_kind": result.answer_kind,
            "test_result": result.explanation_md,
        }
        for item, result in zip(inputs, results)
        if result.answer_kind != "blank"
    ]
    try:
        response = llm_client.call_json(
            system=system, user=json.dumps(payload), max_tokens=3000
        )
        feedback = {
            entry["order_index"]: entry
            for entry in response.get("items", [])
            if isinstance(entry, dict) and isinstance(entry.get("order_index"), int)
        }
        if not feedback:
            return False
        for item, result in zip(inputs, results):
            entry = feedback.get(item.order_index)
            if not entry or result.answer_kind == "blank":
                continue
            explanation = entry.get("explanation")
            if isinstance(explanation, str) and explanation.strip():
                result.explanation_md += "\n\n" + explanation.strip()
            if result.answer_kind == "pseudo_english":
                value = entry.get("conceptual_score", 0)
                if isinstance(value, (int, float)):
                    result.score = max(0, min(40, int(value)))
                    result.per_skill_scores = _score_skills(
                        item, result.score, result.answer_kind
                    )
        return True
    except Exception:
        log.warning("Diagnostic AI feedback unavailable.")
        return False


def grade_diagnostic(items: list[DiagnosticItemInput]) -> DiagnosticResult:
    results = [_grade_item(item) for item in items]
    ai_feedback = _add_ai_feedback(items, results)
    scores: dict[str, list[int]] = {}
    for result in results:
        for skill, score in result.per_skill_scores.items():
            scores.setdefault(skill, []).append(score)
    skill_scores = {
        skill: round(sum(values) / len(values)) for skill, values in scores.items()
    }
    overall = (
        round(sum(result.score for result in results) / len(results)) if results else 0
    )
    weak_skills = sorted(skill_scores, key=skill_scores.get)[:3]
    correct = sum(result.is_correct for result in results)
    summary = f"{correct} of {len(results)} answers passed all tests. Scores are based on executed tests."
    if not ai_feedback:
        summary += " AI-written feedback is currently unavailable."
    return DiagnosticResult(
        items=results,
        skill_scores=skill_scores,
        overall_score=overall,
        summary_md=summary,
        weak_skills=weak_skills,
        source="llm" if ai_feedback else "heuristic",
    )
