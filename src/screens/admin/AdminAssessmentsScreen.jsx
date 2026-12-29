import { useEffect, useState } from 'react';
import { diagnosticApi } from '../../api/diagnostic';

export default function AdminAssessmentsScreen() {
  const [questions, setQuestions] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    diagnosticApi.questions()
      .then((data) => { if (!cancelled) setQuestions(data); })
      .catch((err) => { if (!cancelled) setError(err.message); });
    return () => { cancelled = true; };
  }, []);

  return (
    <div className="max-w-5xl mx-auto p-6">
      <h1 className="text-2xl font-bold text-gray-800 mb-4">Diagnostic assessment</h1>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {!error && !questions && <p className="text-gray-600">Loading questions…</p>}
      {questions && (
        <ol className="bg-white border border-gray-200 rounded-lg divide-y divide-gray-200">
          {questions.map((question, index) => (
            <li key={question.id} className="p-4">
              <p className="text-sm font-semibold text-indigo-700">{index + 1}. {question.skill}</p>
              <p className="mt-1 text-gray-800">{question.question}</p>
              <p className="mt-2 text-sm text-gray-600">{question.example}</p>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
