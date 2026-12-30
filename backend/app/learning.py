"""Learner profile and course recommendations based on recorded practice."""

from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from .course_content import LESSONS, LESSONS_BY_ID
from .exercises import TOPIC_SKILLS
from .models import DiagnosticAttempt, Skill, Submission, UserSkill
from .schemas import LearningInsights, LearningMistake, RecommendedLesson, UserSkillOut


def skill_scores(db: Session, user_id: int) -> list[UserSkillOut]:
    rows = db.execute(
        select(Skill.skill_id, Skill.name, UserSkill.score)
        .outerjoin(
            UserSkill,
            (UserSkill.skill_id == Skill.skill_id) & (UserSkill.user_id == user_id),
        )
        .order_by(Skill.display_order)
    ).all()
    return [
        UserSkillOut(skill_id=sid, name=name, score=score or 0)
        for sid, name, score in rows
    ]


def learner_profile(db: Session, user_id: int) -> dict:
    skills = skill_scores(db, user_id)
    diagnostic = db.scalar(
        select(DiagnosticAttempt.overall_score)
        .where(
            DiagnosticAttempt.user_id == user_id,
            DiagnosticAttempt.status == "completed",
        )
        .order_by(DiagnosticAttempt.diagnostic_attempt_id.desc())
        .limit(1)
    )
    average = sum(s.score for s in skills) / len(skills) if skills else 0
    level = (
        "beginner" if average < 55 else "intermediate" if average < 80 else "advanced"
    )
    return {
        "level": level,
        "diagnostic_score": diagnostic,
        "skill_scores": {s.name: s.score for s in skills},
        "weak_skills": [s.name for s in sorted(skills, key=lambda s: s.score)[:3]],
    }


_ERROR_LESSONS = {
    "compile_error": (
        "conditions",
        "Review Python syntax, control flow and indentation.",
    ),
    "runtime_error": (
        "exceptions",
        "Practice handling runtime errors and invalid inputs.",
    ),
    "wrong_answer": (
        "algorithms",
        "Trace an algorithm and check its output on edge cases.",
    ),
    "time_limit": ("algorithms", "Review algorithm efficiency and time complexity."),
}


def learning_insights(db: Session, user_id: int) -> LearningInsights:
    skills = skill_scores(db, user_id)
    weak = sorted(skills, key=lambda s: s.score)[:3]
    scores = {s.name: s.score for s in skills}
    statuses = db.scalars(
        select(Submission.status)
        .where(Submission.user_id == user_id, Submission.status != "pending")
        .order_by(Submission.submission_id.desc())
        .limit(30)
    ).all()
    errors = Counter(status for status in statuses if status in _ERROR_LESSONS)
    recommendations: list[RecommendedLesson] = []
    seen = set()
    for error, _ in errors.most_common():
        lesson_id, reason = _ERROR_LESSONS[error]
        if lesson_id not in seen:
            lesson = LESSONS_BY_ID[lesson_id]
            recommendations.append(
                RecommendedLesson(
                    lesson_id=lesson.id, title=lesson.title, reason=reason
                )
            )
            seen.add(lesson_id)

    def lesson_score(lesson):
        targets = TOPIC_SKILLS[lesson.practice_topic]
        return sum(scores.get(skill, 0) for skill in targets) / len(targets)

    for lesson in sorted(LESSONS, key=lesson_score):
        if len(recommendations) >= 3:
            break
        if lesson.id in seen:
            continue
        targets = TOPIC_SKILLS[lesson.practice_topic]
        weakest_target = min(targets, key=lambda skill: scores.get(skill, 0))
        recommendations.append(
            RecommendedLesson(
                lesson_id=lesson.id,
                title=lesson.title,
                reason=f"Strengthen {weakest_target} ({scores.get(weakest_target, 0)}%).",
            )
        )
        seen.add(lesson.id)

    return LearningInsights(
        weak_skills=weak,
        recent_attempts=len(statuses),
        mistakes=[
            LearningMistake(error_type=error, count=errors[error])
            for error in _ERROR_LESSONS
        ],
        recommended_lessons=recommendations[:3],
    )
