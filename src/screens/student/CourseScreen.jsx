import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { courseApi } from '../../api/course';
import TutorMarkdown from '../../components/TutorMarkdown';

export default function CourseScreen() {
  const [lessons, setLessons] = useState([]);
  const [searchParams, setSearchParams] = useSearchParams();
  const lessonId = searchParams.get('lesson') || '';
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [lessonError, setLessonError] = useState('');
  const [questionError, setQuestionError] = useState('');

  useEffect(() => {
    let cancelled = false;
    courseApi.lessons()
      .then((data) => { if (!cancelled) setLessons(data); })
      .catch((err) => { if (!cancelled) setLessonError(err.message); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, []);

  const lesson = lessons.find((item) => item.id === lessonId);

  async function handleAsk(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;
    setBusy(true);
    setQuestionError('');
    try {
      const response = await courseApi.ask({
        question: text,
        lesson_id: lessonId || null,
        history: messages.filter((message) => message.source !== 'lesson').slice(-16).map(({ role, content }) => ({ role, content: content.slice(0, 4000) })),
      });
      setMessages((previous) => [...previous, { role: 'student', content: text, source: response.source }, { role: 'tutor', content: response.answer, source: response.source }]);
      if (response.source === 'llm') setQuestion('');
    } catch (err) {
      setQuestionError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="max-w-6xl mx-auto p-6">
      <h1 className="text-2xl font-bold text-gray-800 mb-5">Python Course</h1>
      <div className="grid gap-6 md:grid-cols-2">
        <section className="rounded-lg border border-gray-200 bg-white p-5">
          <label htmlFor="course-lesson" className="block font-semibold text-gray-800 mb-2">Course topic</label>
          <select
            id="course-lesson"
            value={lessonId}
            onChange={(event) => setSearchParams(event.target.value ? { lesson: event.target.value } : {})}
            className="w-full rounded border border-gray-300 px-3 py-2 text-sm"
          >
            <option value="">{loading ? 'Loading topics…' : 'Select a topic'}</option>
            {lessons.map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
          </select>
          {lessonError && <p role="alert" className="mt-3 text-sm text-red-700">{lessonError}</p>}
          {lesson && (
            <div className="mt-4 space-y-4">
              <p className="text-sm text-gray-700">{lesson.explanation}</p>
              <pre translate="no" className="notranslate overflow-x-auto rounded bg-gray-900 p-3 text-sm text-gray-100">{lesson.example}</pre>
              {lesson.practice_topic && (
                <Link to={`/problems?topic=${lesson.practice_topic}`} className="text-sm font-semibold text-indigo-700 hover:underline">Practice this topic</Link>
              )}
            </div>
          )}
        </section>

        <section className="rounded-lg border border-gray-200 bg-white p-5">
          <h2 className="font-semibold text-gray-800">Ask the Python tutor</h2>
          {messages.length > 0 && (
            <div role="log" aria-label="Tutor conversation" className="my-4 max-h-96 space-y-3 overflow-y-auto text-sm">
              {messages.map((message, index) => (
                <div key={index} className={`rounded-md p-3 ${message.role === 'student' ? 'bg-gray-100' : 'bg-indigo-50'}`}>
                  <p className="mb-1 font-semibold text-gray-700">{message.role === 'student' ? 'You' : message.source === 'lesson' ? 'Course notes' : 'Tutor'}</p>
                  <TutorMarkdown text={message.content} />
                </div>
              ))}
            </div>
          )}
          <form onSubmit={handleAsk} className="mt-4 space-y-3">
            <label htmlFor="course-question" className="sr-only">Your Python question</label>
            <textarea
              id="course-question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="What is the difference between a list and a tuple?"
              className="w-full rounded border border-gray-300 p-3 text-sm"
              maxLength={2000}
              rows={3}
            />
            {questionError && <p role="alert" className="text-sm text-red-700">{questionError}</p>}
            <button type="submit" disabled={busy || !question.trim()} className="rounded bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50">
              {busy ? 'Getting an answer…' : 'Ask tutor'}
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}
