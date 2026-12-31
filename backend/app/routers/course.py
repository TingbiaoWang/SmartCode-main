import json
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..course_content import LESSONS, LESSONS_BY_ID
from ..database import get_db
from ..deps import require_diagnostic_complete
from ..learning import learner_profile
from ..llm import client as llm_client
from ..models import User
from ..schemas import CourseAnswer, CourseLessonOut, CourseQuestion

router = APIRouter(prefix="/course", tags=["course"])
log = logging.getLogger(__name__)


@router.get("/lessons", response_model=list[CourseLessonOut])
def lessons(user: User = Depends(require_diagnostic_complete)):
    return LESSONS


@router.post("/ask", response_model=CourseAnswer)
def ask_question(
    payload: CourseQuestion,
    user: User = Depends(require_diagnostic_complete),
    db: Session = Depends(get_db),
) -> CourseAnswer:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Enter a Python question.")
    lesson = LESSONS_BY_ID.get(payload.lesson_id) if payload.lesson_id else None
    if payload.lesson_id and lesson is None:
        raise HTTPException(status_code=404, detail="Course topic not found.")

    failure = "AI is not configured. Ask an administrator to configure an AI provider."
    if llm_client.is_available():
        try:
            response = llm_client.call_json(
                system=(
                    "You are a Python course tutor. Answer questions about Python and programming "
                    "in the student's language. Explain concepts clearly, show a short accurate example "
                    "when useful. Use the actual learner profile: beginners need simple language and examples, "
                    "advanced learners can handle more depth. Pay special attention to weak skills. "
                    "For complex topics teach one manageable step at a time and check understanding; "
                    "if the student is confused or mistaken, re-explain before advancing. For a separate new question, answer it directly. If the request is "
                    "outside the course, gently guide it back. Return JSON with one string field 'answer'."
                ),
                user=json.dumps(
                    {
                        "question": question,
                        "lesson": lesson.title if lesson else None,
                        "lesson_notes": lesson.explanation if lesson else None,
                        "learner_profile": learner_profile(db, user.user_id),
                        "history": [
                            message.model_dump() for message in payload.history
                        ],
                    },
                    ensure_ascii=False,
                ),
                max_tokens=1500,
            )
            answer = response.get("answer")
            if isinstance(answer, str) and answer.strip():
                return CourseAnswer(answer=answer.strip(), source="llm")
            failure = "The AI provider returned an empty answer. Try again."
        except llm_client.LLMError as exc:
            failure = str(exc)
        except Exception:
            log.warning("Course tutor unavailable.")
            failure = "The AI provider could not answer this question. Try again."

    if lesson:
        answer = f"{failure}\n\nCourse note:\n\n{lesson.explanation}\n\n```python\n{lesson.example}\n```"
    else:
        answer = f"{failure} Select a course topic to review its lesson and example."
    return CourseAnswer(answer=answer, source="lesson")
