from pathlib import Path
from datetime import datetime
import shutil
import sys

ROOT = Path(__file__).resolve().parent

schema_path = ROOT / "backend" / "app" / "schemas.py"
router_path = ROOT / "backend" / "app" / "routers" / "problems.py"
editor_path = ROOT / "src" / "screens" / "student" / "EditorScreen.jsx"

schema_old = '''    source: Literal["llm", "heuristic", "sandbox"]


class SkillDelta(BaseModel):'''
schema_new = '''    source: Literal["llm", "heuristic", "sandbox"]
    # Detailed AI evaluation fields; plain Run leaves these empty.
    score: Optional[int] = None
    score_correctness: Optional[int] = None
    score_edge_cases: Optional[int] = None
    score_code_quality: Optional[int] = None
    score_time_complexity: Optional[int] = None
    inferred_big_o: Optional[str] = None
    summary_md: Optional[str] = None
    bullets: list[FeedbackBullet] = Field(default_factory=list)
    runtime_ms: Optional[int] = None
    memory_kb: Optional[int] = None


class SkillDelta(BaseModel):'''

router_old = '''    return RunResult(
        cases=cases_out,
        passed_count=result.passed_count,
        total_count=result.total_count,
        all_passed=all_passed,
        status=result.status,
        source=result.source,
    )'''
router_new = '''    return RunResult(
        cases=cases_out,
        passed_count=result.passed_count,
        total_count=result.total_count,
        all_passed=all_passed,
        status=result.status,
        source=result.source,
        score=result.score,
        score_correctness=result.score_correctness,
        score_edge_cases=result.score_edge_cases,
        score_code_quality=result.score_code_quality,
        score_time_complexity=result.score_time_complexity,
        inferred_big_o=result.inferred_big_o,
        summary_md=result.summary_md,
        bullets=[
            FeedbackBullet(kind=b.kind, text=b.text)
            for b in result.bullets
        ],
        runtime_ms=result.runtime_ms,
        memory_kb=result.memory_kb,
    )'''

editor_old = '''  const adj = runResult.score_adjustment;
  return (
    <div className="space-y-3">
      {runResult.denied && ('''
editor_new = '''  const adj = runResult.score_adjustment;
  return (
    <div className="space-y-3">
      {runResult.source === 'llm' && <AiEvaluationPanel result={runResult} />}
      {runResult.source === 'heuristic' && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900">
          Gemini detailed evaluation did not complete. The test results below use the available fallback; detailed AI code review is unavailable for this run.
        </div>
      )}
      {runResult.source === 'sandbox' && (
        <div className="rounded-lg border border-blue-200 bg-blue-50 p-3 text-xs text-blue-900">
          This is a plain Run result. Click <strong>Run with AI</strong> to request the AI code review.
        </div>
      )}
      {runResult.denied && ('''

panel_anchor = "// Reusable per-case list (also used on FeedbackScreen)."
panel = r'''function AiEvaluationPanel({ result }) {
  const metrics = [
    ['Correctness', result.score_correctness],
    ['Edge cases', result.score_edge_cases],
    ['Code quality', result.score_code_quality],
    ['Time complexity', result.score_time_complexity],
  ];

  return (
    <section className="rounded-lg border border-indigo-200 bg-indigo-50/60 p-3 space-y-3">
      <div className="flex items-center justify-between gap-2">
        <h3 className="flex items-center gap-2 text-sm font-bold text-indigo-900">
          <Sparkles className="w-4 h-4" />
          AI code review
        </h3>
        <span className="rounded-full bg-indigo-600 px-2.5 py-1 text-xs font-bold text-white">
          Overall {result.score ?? '—'}/100
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2">
        {metrics.map(([label, value]) => (
          <div key={label} className="rounded-md border border-indigo-100 bg-white p-2">
            <div className="text-[11px] text-gray-500">{label}</div>
            <div className="mt-0.5 text-lg font-bold text-indigo-700">
              {value ?? '—'}<span className="ml-0.5 text-xs font-normal text-gray-400">/100</span>
            </div>
          </div>
        ))}
      </div>

      {result.inferred_big_o && (
        <div className="rounded-md bg-white px-3 py-2 text-xs text-gray-700">
          <span className="font-semibold text-gray-500">Estimated time complexity: </span>
          <code className="font-semibold text-indigo-700">{result.inferred_big_o}</code>
        </div>
      )}

      {result.summary_md && (
        <div className="rounded-md bg-white p-3">
          <div className="mb-1 text-xs font-semibold text-gray-500">Overall feedback</div>
          <p className="whitespace-pre-line text-sm leading-relaxed text-gray-800">
            {result.summary_md}
          </p>
        </div>
      )}

      {result.bullets?.length > 0 && (
        <div className="rounded-md bg-white p-3">
          <div className="mb-2 text-xs font-semibold text-gray-500">Suggestions</div>
          <ul className="space-y-1.5">
            {result.bullets.map((bullet, index) => (
              <li
                key={index}
                className={`text-xs leading-relaxed ${
                  bullet.kind === 'good' ? 'text-green-800' : 'text-amber-800'
                }`}
              >
                <span className="mr-1 font-bold">
                  {bullet.kind === 'good' ? '✓' : '•'}
                </span>
                {bullet.text}
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}

'''

# Validate all expected source anchors before modifying anything.
targets = [
    (schema_path, schema_old, schema_new, "schemas.py"),
    (router_path, router_old, router_new, "problems.py"),
]

if not editor_path.exists():
    print(f"ERROR: File not found: {editor_path}")
    sys.exit(1)

for path, old, new, label in targets:
    if not path.exists():
        print(f"ERROR: File not found: {path}")
        sys.exit(1)
    count = path.read_text(encoding="utf-8").count(old)
    if count != 1:
        print(f"ERROR: Expected exactly one matching anchor in {label}, found {count}. No files were changed.")
        sys.exit(1)

editor_text = editor_path.read_text(encoding="utf-8")
if editor_text.count(editor_old) != 1 or editor_text.count(panel_anchor) != 1:
    print(
        "ERROR: EditorScreen.jsx does not match the expected source layout "
        f"(main anchor: {editor_text.count(editor_old)}, panel anchor: {editor_text.count(panel_anchor)}). "
        "No files were changed."
    )
    sys.exit(1)

# Prepare all updated contents in memory.
updated = []
for path, old, new, label in targets:
    updated.append((path, path.read_text(encoding="utf-8").replace(old, new, 1)))

editor_updated = editor_text.replace(editor_old, editor_new, 1)
editor_updated = editor_updated.replace(panel_anchor, panel + panel_anchor, 1)
updated.append((editor_path, editor_updated))

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
for path, new_text in updated:
    backup = path.with_name(path.name + f".bak_ai_review_{stamp}")
    shutil.copy2(path, backup)
    path.write_text(new_text, encoding="utf-8", newline="\n")
    print(f"Updated: {path.relative_to(ROOT)}")
    print(f"Backup:  {backup.relative_to(ROOT)}")

print("\nAI evaluation display changes applied. Restart backend and frontend, then test with Run with AI.")
