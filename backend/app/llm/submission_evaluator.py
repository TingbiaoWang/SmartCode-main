"""Evaluate Python submissions using executed test cases and optional Gemini feedback.

Run uses visible cases; Submit also uses hidden cases. The sandbox determines
the test verdict, while Gemini provides explanations and qualitative scores.
"""

from __future__ import annotations

import ast
import logging
from typing import Any, Literal

from pydantic import BaseModel

from . import client as llm_client
from ..sandbox import (
    CaseExecutionResult,
    execution_status,
    get_problem_config,
    run_all_cases as _sandbox_run,
)

log = logging.getLogger("ai_tutor.llm.evaluator")


class TestCaseSnapshot(BaseModel):
    case_index: int  # 1-based, matches what the LLM should reference
    name: str | None
    visibility: Literal["sample", "public", "hidden"]
    input_blob: str
    expected_blob: str


class EvaluationInput(BaseModel):
    problem_slug: str  # routes the sandbox to the right method/adapters
    problem_title: str
    difficulty: Literal["easy", "medium", "hard"]
    statement_md: str
    constraints_md: str | None
    cases: list[TestCaseSnapshot]  # everything the LLM gets to see for this evaluation
    language: str
    code: str


Severity = Literal["minor", "moderate", "severe"]

# Score penalty (points) per failed-test-case severity. Used by the submissions
# router to discount the final score when a user finally passes after earlier
# failed attempts.
SEVERITY_POINTS: dict[str, int] = {"minor": 1, "moderate": 2, "severe": 3}


class TestCaseResult(BaseModel):
    case_index: int
    name: str | None
    visibility: Literal["sample", "public", "hidden"]
    input_blob: str
    expected_blob: str
    predicted_output: str  # actual sandbox output or execution error
    passed: bool
    explanation_md: str  # populated mainly when passed=False
    severity: Severity | None = None  # only meaningful when passed=False


class FeedbackBullet(BaseModel):
    kind: Literal["good", "warn"]
    text: str


class EvaluationResult(BaseModel):
    cases: list[TestCaseResult]
    passed_count: int
    total_count: int
    status: Literal[
        "accepted", "wrong_answer", "runtime_error", "time_limit", "compile_error"
    ]
    score: int
    score_correctness: int
    score_edge_cases: int
    score_code_quality: int
    score_time_complexity: int
    inferred_big_o: str | None
    summary_md: str
    bullets: list[FeedbackBullet]
    source: Literal["llm", "heuristic"]
    ai_message: str | None = None
    runtime_ms: int = 0
    memory_kb: int = 0


_SYSTEM_PROMPT = """You are the grading engine for an adaptive programming tutor. A student submits a Python solution to a problem; your job is to explain the executed test results and teach them where the solution falls short.

For each submission you are given:
  - the problem statement and constraints
  - a list of test cases (input + expected output), each with a 1-based `case_index`
  - the student's code

Python has already executed every supplied test case. Its reported pass/fail, actual output,
and errors are authoritative. Copy those results exactly, including results that happen
to match a sample by coincidence. Explain failures with targeted hints. If code hardcodes
outputs, ignores input, or has poor complexity, flag the issue in qualitative feedback.

Scoring rubric (0-100 each):
  - score_correctness: % of test cases the code would pass. Be strict.
  - score_edge_cases: how well it handles boundary inputs (empty arrays, n=1, max/min values). 0 if it would clearly crash on a common edge.
  - score_code_quality: naming, structure, idiomatic Python. 70 is normal; 90+ for clean, well-named code.
  - score_time_complexity: 100 for optimal, 70 for one factor off, 30-50 for clearly suboptimal.

`status`:
  - "accepted" only if every test case passes
  - "wrong_answer" if an executed case returns the wrong value
  - "runtime_error" for an observed execution exception
  - "compile_error" for an observed syntax error
  - "time_limit" for an observed timeout

`score` (overall): roughly 0.55*correctness + 0.15*edge_cases + 0.15*code_quality + 0.15*time_complexity, rounded.

For each TestCaseResult:
  - `case_index`: copy verbatim from the input
  - `predicted_output`: the actual output reported by the sandbox (one line if possible; use the same format as `expected_blob`). For a runtime/compile error, put the error class + message here.
  - `passed`: true only if predicted_output is semantically equal to expected_blob
  - `explanation_md`: for FAILED cases, write 1-3 sentences explaining (a) what the code actually does on this input, (b) why that's wrong, (c) a concrete hint for fixing it. For PASSED cases, leave this empty string or a short positive note like "Handled correctly via X.".
  - `severity`: ONLY for FAILED cases — one of "minor", "moderate", "severe":
      * "minor": cosmetic mismatch (output formatting, extra whitespace, off-by-one only on a rare edge case, wrong sort order when problem allows any order).
      * "moderate": logic gap that breaks a clear edge case (empty input, single element, duplicates, negatives) while the core algorithm is on the right track.
      * "severe": fundamental error (algorithm is wrong, code crashes, wrong return type, ignores the problem, stub/empty body, or fails any of the main sample cases).
    Be honest. Multiple severe failures across cases is normal for a broken solution.
    For PASSED cases, omit severity or set it to null.

`bullets`: 3-5 specific, actionable items, each with kind="good" or kind="warn". Be concrete. Never just say "looks good".

Respond with a single JSON object, no prose, no code fences:

{
  "cases": [
    {
      "case_index": int,
      "predicted_output": str,
      "passed": bool,
      "explanation_md": str,
      "severity": "minor" | "moderate" | "severe" | null
    }
  ],
  "passed_count": int,
  "total_count": int,
  "status": "accepted" | "wrong_answer" | "runtime_error" | "time_limit" | "compile_error",
  "score": int,
  "score_correctness": int,
  "score_edge_cases": int,
  "score_code_quality": int,
  "score_time_complexity": int,
  "inferred_big_o": "O(...)",
  "summary_md": "1-2 sentences",
  "bullets": [{"kind": "good"|"warn", "text": "..."}]
}"""


def evaluate_submission(
    inp: EvaluationInput, *, enforce_cheat: bool = True
) -> EvaluationResult:
    """Execute each test first; Gemini adds qualitative feedback to the verdict."""
    sandbox = _run_sandbox(inp)
    baseline = _evaluate_from_sandbox_only(inp, sandbox)
    result = baseline
    if llm_client.is_available():
        try:
            review = _evaluate_with_llm(inp, sandbox)
            result = _overlay_sandbox(review, baseline)
        except llm_client.LLMError as exc:
            result.ai_message = str(exc)
        except Exception:
            log.warning("AI review returned unusable data.")
            result.ai_message = (
                "The AI provider could not complete the code review. Try again."
            )
    else:
        result.ai_message = (
            "AI is not configured. Ask an administrator to configure an AI provider."
        )

    cheat = _detect_lucky_coincidence(inp.code)
    if cheat is not None:
        if enforce_cheat and result.status == "accepted":
            return _force_cheat_result(result, inp, cheat)
        result.bullets.append(
            FeedbackBullet(kind="warn", text=f"Review this solution: {cheat}.")
        )
    return result


# ---- Sandbox helpers ----


def _run_sandbox(inp: EvaluationInput) -> dict[int, CaseExecutionResult]:
    """Run all cases through the Python subprocess sandbox.

    Returns a mapping from case index to the execution result.
    """
    if get_problem_config(inp.problem_slug) is None:
        raise ValueError(f"No Python execution configuration for {inp.problem_slug}.")
    payload_cases = [
        {
            "case_index": c.case_index,
            "input_blob": c.input_blob,
            "expected_blob": c.expected_blob,
        }
        for c in inp.cases
    ]
    rows = _sandbox_run(slug=inp.problem_slug, user_code=inp.code, cases=payload_cases)
    return {r.case_index: r for r in rows}


def _overlay_sandbox(
    review: EvaluationResult, baseline: EvaluationResult
) -> EvaluationResult:
    """Retain the measured cases, counts, outputs and status for every AI review."""
    annotations = {case.case_index: case for case in review.cases}
    cases = []
    consistent = True
    for case in baseline.cases:
        annotation = annotations.get(case.case_index)
        if annotation and annotation.passed == case.passed:
            if not case.passed and annotation.explanation_md:
                case = case.model_copy(
                    update={
                        "explanation_md": case.explanation_md
                        + "\n\n"
                        + annotation.explanation_md,
                        "severity": annotation.severity or case.severity,
                    }
                )
        else:
            consistent = False
        cases.append(case)

    if not consistent:
        baseline.ai_message = "The AI provider returned inconsistent test feedback. The measured Python results are shown below."
        return baseline

    score = round(
        0.55 * baseline.score_correctness
        + 0.15 * review.score_edge_cases
        + 0.15 * review.score_code_quality
        + 0.15 * review.score_time_complexity
    )
    summary = f"Python tests: {baseline.passed_count}/{baseline.total_count} passed. {review.summary_md}"
    return review.model_copy(
        update={
            "cases": cases,
            "passed_count": baseline.passed_count,
            "total_count": baseline.total_count,
            "status": baseline.status,
            "score": 0 if baseline.status == "compile_error" else score,
            "score_correctness": baseline.score_correctness,
            "summary_md": summary,
            "runtime_ms": baseline.runtime_ms,
            "memory_kb": baseline.memory_kb,
        }
    )


def _infer_severity_from_visibility(visibility: str, error: str | None) -> Severity:
    """Reasonable default severity when the LLM didn't label the case."""
    if error and ("Error" in error or "Exception" in error or "Timed out" in error):
        return "severe"
    if visibility == "sample":
        return "severe"  # failing a sample case is a fundamental break
    if visibility == "public":
        return "moderate"
    return "moderate"


def _evaluate_from_sandbox_only(
    inp: EvaluationInput, sandbox: dict[int, CaseExecutionResult]
) -> EvaluationResult:
    """Build a result from measured execution before requesting AI feedback."""
    cases: list[TestCaseResult] = []
    for c in inp.cases:
        sb = sandbox.get(c.case_index)
        if sb is None:
            cases.append(
                TestCaseResult(
                    case_index=c.case_index,
                    name=c.name,
                    visibility=c.visibility,
                    input_blob=c.input_blob,
                    expected_blob=c.expected_blob,
                    predicted_output="(not evaluated)",
                    passed=False,
                    explanation_md="Python did not return an execution result for this case.",
                    severity="moderate",
                )
            )
            continue
        predicted = sb.actual_output or (sb.error or "(no output)")
        explanation = ""
        severity: Severity | None = None
        if not sb.passed:
            severity = _infer_severity_from_visibility(c.visibility, sb.error)
            explanation = f"Got `{predicted}`, expected `{sb.expected_output}`." + (
                f" ({sb.error})" if sb.error else ""
            )
        cases.append(
            TestCaseResult(
                case_index=c.case_index,
                name=c.name,
                visibility=c.visibility,
                input_blob=c.input_blob,
                expected_blob=c.expected_blob,
                predicted_output=predicted,
                passed=sb.passed,
                explanation_md=explanation,
                severity=severity,
            )
        )

    passed = sum(1 for c in cases if c.passed)
    total = len(cases)
    status = execution_status(list(sandbox.values()))
    if len(sandbox) != total:
        status = "runtime_error"
    correctness = round(100 * passed / total) if total else 0
    bullets = [
        FeedbackBullet(
            kind="good" if passed == total else "warn",
            text=f"{passed}/{total} test cases passed in the Python sandbox.",
        ),
        FeedbackBullet(
            kind="warn",
            text="The AI grader is offline, so qualitative feedback (code quality, time complexity insights) isn't available right now — only pass/fail.",
        ),
    ]
    return EvaluationResult(
        cases=cases,
        passed_count=passed,
        total_count=total,
        status=status,
        score=correctness,  # measured pass rate
        score_correctness=correctness,
        score_edge_cases=0,
        score_code_quality=0,
        score_time_complexity=0,
        inferred_big_o=None,
        summary_md=(
            f"Sandbox-only grading: {passed}/{total} cases pass. "
            "AI commentary is unavailable."
        ),
        bullets=bullets,
        source="heuristic",
        runtime_ms=sum(sb.elapsed_ms for sb in sandbox.values()),
        memory_kb=max(
            (sb.peak_memory_kb for sb in sandbox.values()),
            default=0,
        ),
    )


def _detect_lucky_coincidence(code: str) -> str | None:
    """
    Return a reason string if the code is a trivial non-solution, else None.

    Detects:
      - The user-facing solver function has a body that's a single `return <constant>`
      - The user-facing solver function never references any of its parameters

    "User-facing solver" = the longest non-dunder method on the Solution class.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None

    target_fn: ast.FunctionDef | None = None
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Solution":
            for body in node.body:
                if isinstance(body, ast.FunctionDef) and not body.name.startswith("_"):
                    if target_fn is None or len(body.body) > len(target_fn.body):
                        target_fn = body
    if target_fn is None:
        return None

    # Pattern 1: single statement, `return <literal>`
    if len(target_fn.body) == 1 and isinstance(target_fn.body[0], ast.Return):
        ret = target_fn.body[0].value
        if isinstance(ret, ast.Constant):
            return (
                f"the function body is just `return {ret.value!r}` regardless of input"
            )
        if (
            isinstance(ret, (ast.List, ast.Set, ast.Tuple))
            and not ret.elts
            or isinstance(ret, ast.Dict)
            and not ret.keys
        ):
            return "the function body is just `return <empty container>` regardless of input"

    # Pattern 2: function body never references its parameters/args.
    param_names = {a.arg for a in target_fn.args.args if a.arg != "self"}
    if param_names:
        referenced = {n.id for n in ast.walk(target_fn) if isinstance(n, ast.Name)}
        if not (param_names & referenced):
            return (
                f"the function body never references its parameters "
                f"({', '.join(sorted(param_names))})"
            )

    return None


def _force_cheat_result(
    result: EvaluationResult, inp: EvaluationInput, reason: str
) -> EvaluationResult:
    """Override the evaluator output to mark all cases as severe failures."""
    explanation = (
        f"This solution does not derive its answer from the input — {reason}. "
        "A coincidental match with an expected output is not a real solution."
    )
    new_cases = [
        TestCaseResult(
            case_index=c.case_index,
            name=c.name,
            visibility=c.visibility,
            input_blob=c.input_blob,
            expected_blob=c.expected_blob,
            predicted_output=c.predicted_output,
            passed=False,
            explanation_md=explanation,
            severity="severe",
        )
        for c in result.cases
    ]
    cheat_bullet = FeedbackBullet(
        kind="warn",
        text=(
            "Hardcoded / constant-returning solutions are not accepted, even if "
            "they happen to match the sample outputs. Implement a real algorithm "
            "that uses the input."
        ),
    )
    other_bullets = [b for b in result.bullets if "constant" not in b.text.lower()]
    return EvaluationResult(
        cases=new_cases,
        passed_count=0,
        total_count=result.total_count,
        status="wrong_answer",
        score=0,
        score_correctness=0,
        score_edge_cases=0,
        score_code_quality=max(0, min(result.score_code_quality, 30)),
        score_time_complexity=0,
        inferred_big_o=None,
        summary_md=(
            "Submission rejected: this solution does not actually solve the problem. "
            + reason.capitalize()
            + "."
        ),
        bullets=[cheat_bullet, *other_bullets],
        source=result.source,
        ai_message=result.ai_message,
        runtime_ms=result.runtime_ms,
        memory_kb=result.memory_kb,
    )


def run_submission(inp: EvaluationInput) -> EvaluationResult:
    """Lightweight Run: same evaluator, but the caller only supplies visible cases."""
    return evaluate_submission(inp, enforce_cheat=False)


# --------------------------- LLM path ---------------------------


def _evaluate_with_llm(
    inp: EvaluationInput, sandbox: dict[int, CaseExecutionResult]
) -> EvaluationResult:
    user_text = _build_user_prompt(inp, sandbox)
    raw = llm_client.call_json(system=_SYSTEM_PROMPT, user=user_text, max_tokens=4096)
    metrics = ("score_edge_cases", "score_code_quality", "score_time_complexity")
    if not all(isinstance(raw.get(metric), (int, float)) for metric in metrics):
        raise llm_client.LLMError(
            "The AI provider did not return complete code review scores. Try again."
        )

    total = len(inp.cases)
    cases_by_idx = {c.case_index: c for c in inp.cases}

    cases_out: list[TestCaseResult] = []
    seen: set[int] = set()
    for entry in raw.get("cases") or []:
        if not isinstance(entry, dict):
            continue
        try:
            idx = int(entry.get("case_index"))
        except (TypeError, ValueError):
            continue
        snap = cases_by_idx.get(idx)
        if snap is None or idx in seen:
            raise llm_client.LLMError(
                "The AI provider returned invalid or duplicate case IDs. Try again."
            )
        if not isinstance(entry.get("passed"), bool):
            continue
        seen.add(idx)
        passed = entry["passed"]
        sev_raw = entry.get("severity")
        severity = sev_raw if sev_raw in ("minor", "moderate", "severe") else None
        if passed:
            severity = None
        elif severity is None:
            # LLM forgot to label a failure; default to moderate so the penalty still
            # bites without over-punishing.
            severity = "moderate"
        cases_out.append(
            TestCaseResult(
                case_index=idx,
                name=snap.name,
                visibility=snap.visibility,
                input_blob=snap.input_blob,
                expected_blob=snap.expected_blob,
                predicted_output=str(entry.get("predicted_output") or ""),
                passed=passed,
                explanation_md=str(entry.get("explanation_md") or "").strip(),
                severity=severity,
            )
        )
    if seen != set(cases_by_idx):
        raise llm_client.LLMError(
            "The AI provider did not return feedback for every test case. Try again."
        )
    cases_out.sort(key=lambda c: c.case_index)

    bullets = []
    for b in raw.get("bullets") or []:
        if not isinstance(b, dict):
            continue
        kind = b.get("kind")
        text = b.get("text")
        if kind in ("good", "warn") and isinstance(text, str) and text.strip():
            bullets.append(FeedbackBullet(kind=kind, text=text.strip()))
    if not bullets:
        bullets = [FeedbackBullet(kind="warn", text="No detailed feedback available.")]

    passed_count = sum(1 for c in cases_out if c.passed)
    status = raw.get("status")
    if status not in (
        "accepted",
        "wrong_answer",
        "runtime_error",
        "time_limit",
        "compile_error",
    ):
        status = "accepted" if passed_count == total else "wrong_answer"
    # Enforce internal consistency: any failure means not "accepted".
    if status == "accepted" and passed_count != total:
        status = "wrong_answer"

    return EvaluationResult(
        cases=cases_out,
        passed_count=passed_count,
        total_count=total,
        status=status,
        score=_clamp_int(raw.get("score"), 0, 100, default=_default_overall(raw)),
        score_correctness=_clamp_int(raw.get("score_correctness"), 0, 100),
        score_edge_cases=_clamp_int(raw.get("score_edge_cases"), 0, 100),
        score_code_quality=_clamp_int(raw.get("score_code_quality"), 0, 100),
        score_time_complexity=_clamp_int(raw.get("score_time_complexity"), 0, 100),
        inferred_big_o=(
            str(raw.get("inferred_big_o")) if raw.get("inferred_big_o") else None
        ),
        summary_md=str(raw.get("summary_md") or "").strip() or "Solution evaluated.",
        bullets=bullets,
        source="llm",
    )


def _build_user_prompt(
    inp: EvaluationInput, sandbox: dict[int, CaseExecutionResult]
) -> str:
    parts = [
        f"# Problem: {inp.problem_title} ({inp.difficulty})\n",
        f"## Statement\n{inp.statement_md}\n",
    ]
    if inp.constraints_md:
        parts.append(f"## Constraints\n{inp.constraints_md}\n")

    if sandbox:
        parts.append(
            "## Sandbox execution results (AUTHORITATIVE)\n"
            "We already ran the student's code in a real Python interpreter against "
            "every case. Use these verdicts when setting `passed` — DO NOT contradict them. "
            "Your job is to provide good `explanation_md` for failed cases (what went wrong "
            "and how to fix it) and the qualitative scores (edge cases, code quality, time "
            "complexity).\n"
        )

    parts.append(f"## Test cases ({len(inp.cases)})")
    for tc in inp.cases:
        suffix = f" — {tc.name}" if tc.name else ""
        parts.append(f"### Case {tc.case_index}{suffix} (visibility: {tc.visibility})")
        parts.append(f"Input:\n```\n{tc.input_blob}\n```")
        parts.append(f"Expected output:\n```\n{tc.expected_blob}\n```")
        sb = sandbox.get(tc.case_index)
        if sb is not None:
            verdict = "PASSED" if sb.passed else "FAILED"
            actual = sb.actual_output or "(none)"
            err = f" — runtime: {sb.error}" if sb.error else ""
            parts.append(f"**Sandbox: {verdict}**. Actual output: `{actual}`{err}")

    parts.append(
        f"\n## Student submission ({inp.language})\n```{inp.language}\n{inp.code}\n```\n"
        "\nNow grade it. For each test case, copy the sandbox verdict into `passed`, "
        "set `predicted_output` to the sandbox's actual output, and write a useful `explanation_md` for failures. "
        "Respond with the JSON object specified in your system instructions."
    )
    return "\n".join(parts)


def _default_overall(raw: dict[str, Any]) -> int:
    corr = _clamp_int(raw.get("score_correctness"), 0, 100)
    edge = _clamp_int(raw.get("score_edge_cases"), 0, 100)
    qual = _clamp_int(raw.get("score_code_quality"), 0, 100)
    timec = _clamp_int(raw.get("score_time_complexity"), 0, 100)
    return round(0.55 * corr + 0.15 * edge + 0.15 * qual + 0.15 * timec)


# --------------------------- small helpers ---------------------------------


def _clamp_int(value: Any, lo: int, hi: int, *, default: int = 0) -> int:
    try:
        n = int(value)
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, n))


__all__ = [
    "TestCaseSnapshot",
    "EvaluationInput",
    "EvaluationResult",
    "TestCaseResult",
    "FeedbackBullet",
    "evaluate_submission",
    "run_submission",
]
