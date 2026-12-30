import { AlertCircle, CheckCircle2, XCircle } from 'lucide-react';

export default function CaseResultsList({ result }) {
  const allPassed = result.all_passed ?? (result.passed_count === result.total_count);
  return (
    <div className="space-y-3">
      <div
        className={`flex items-center gap-2 text-sm font-semibold ${
          allPassed ? 'text-green-700' : 'text-red-700'
        }`}
      >
        {allPassed ? (
          <CheckCircle2 className="w-5 h-5" />
        ) : (
          <XCircle className="w-5 h-5" />
        )}
        <span>{allPassed ? 'All test cases passed' : `${result.passed_count}/${result.total_count} test cases passed`}</span>
        {!allPassed && result.status && <span className="font-normal capitalize">({result.status.replaceAll('_', ' ')})</span>}
        {result.source === 'sandbox' && (
          <span className="ml-2 text-[10px] uppercase font-normal text-gray-500">plain run -- no AI commentary</span>
        )}
        {result.source === 'heuristic' && (
          <span className="ml-2 text-[10px] uppercase font-normal text-gray-500">heuristic only (AI offline)</span>
        )}
      </div>

      <div className="space-y-2">
        {result.cases.map((c) => (
          <CaseResultRow key={c.case_index} c={c} />
        ))}
      </div>
    </div>
  );
}

function CaseResultRow({ c }) {
  return (
    <div
      className={`border rounded-lg overflow-hidden ${
        c.passed ? 'border-green-200 bg-green-50/40' : 'border-red-200 bg-red-50/40'
      }`}
    >
      <div
        className={`px-3 py-1.5 text-xs font-semibold flex items-center justify-between ${
          c.passed ? 'text-green-800' : 'text-red-800'
        }`}
      >
        <span className="flex items-center gap-1.5">
          {c.passed ? (
            <CheckCircle2 className="w-4 h-4" />
          ) : (
            <XCircle className="w-4 h-4" />
          )}
          <span>{`Case ${c.case_index} — ${c.passed ? 'Passed' : 'Failed'}`}</span>
        </span>
        <span className="flex items-center gap-2">
          {!c.passed && c.severity && <SeverityBadge severity={c.severity} />}
          <span className="text-[10px] uppercase tracking-wide opacity-70">{c.visibility}</span>
        </span>
      </div>
      <div className="px-3 pb-2 pt-1 grid grid-cols-1 md:grid-cols-3 gap-2 text-xs">
        <Field label="Input" value={c.input_blob} />
        <Field label="Expected" value={c.expected_blob} />
        <Field label="Your output" value={c.predicted_output || '(no output)'} highlight={!c.passed} />
      </div>
      {c.explanation_md && !c.passed && (
        <div className="px-3 pb-3 text-xs text-red-900 bg-red-50 border-t border-red-200">
          <div className="flex items-start gap-2">
            <AlertCircle className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
            <span className="whitespace-pre-line">{c.explanation_md}</span>
          </div>
        </div>
      )}
    </div>
  );
}

function SeverityBadge({ severity }) {
  const styles =
    severity === 'severe'
      ? 'bg-red-200 text-red-900 border-red-300'
      : severity === 'moderate'
      ? 'bg-orange-200 text-orange-900 border-orange-300'
      : 'bg-yellow-100 text-yellow-900 border-yellow-300';
  return (
    <span
      className={`text-[10px] uppercase tracking-wide font-semibold border rounded px-1.5 py-0.5 ${styles}`}
      title={
        severity === 'severe'
          ? 'Major bug — fundamental logic or crash'
          : severity === 'moderate'
          ? 'Missed edge case or partial logic gap'
          : 'Minor mismatch — likely cosmetic'
      }
    >
      {severity}
    </span>
  );
}

function Field({ label, value, highlight }) {
  return (
    <div>
      <div className="text-[10px] uppercase text-gray-500 font-semibold mb-0.5">{label}</div>
      <pre
        translate="no"
        className={`notranslate font-mono rounded px-2 py-1 whitespace-pre-wrap break-all text-xs ${
          highlight ? 'bg-red-100 text-red-900' : 'bg-white text-gray-800'
        }`}
      >
        {value}
      </pre>
    </div>
  );
}
