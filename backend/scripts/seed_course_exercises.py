"""Add course exercises to an initialized SmartCode database without resetting it.

Run from backend: python -m scripts.seed_course_exercises
"""

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalogue_expansion import EXERCISES, STARTER
from app.course_content import LESSONS_BY_ID
from app.database import SessionLocal
from app.models import Problem, ProblemSkill, Skill, TestCase


def seed_course_exercises(db: Session) -> int:
    skills = {skill.name: skill.skill_id for skill in db.scalars(select(Skill))}
    required_skills = {name for exercise in EXERCISES for name in exercise.skills}
    if not required_skills.issubset(skills):
        raise ValueError("Initialize the core skills before adding course exercises.")

    existing = set(db.scalars(select(Problem.slug)))
    added = 0
    for exercise in EXERCISES:
        if exercise.slug in existing:
            continue
        lesson = LESSONS_BY_ID[exercise.lesson]
        problem = Problem(
            slug=exercise.slug,
            title=exercise.title,
            difficulty=exercise.difficulty,
            source="course",
            estimated_minutes={"easy": 10, "medium": 20, "hard": 30}[
                exercise.difficulty
            ],
            statement_md=exercise.statement
            + "\n\nImplement solve(self, data) and return the result.",
            starter_code_md=STARTER,
            cheatsheet_md=f"## {lesson.title}\n{lesson.explanation}\n```python\n{lesson.example}\n```",
            is_active=True,
        )
        db.add(problem)
        db.flush()
        db.add_all(
            ProblemSkill(problem_id=problem.problem_id, skill_id=skills[name])
            for name in exercise.skills
        )
        for index, (data, expected) in enumerate(exercise.cases, 1):
            db.add(
                TestCase(
                    problem_id=problem.problem_id,
                    name=f"Case {index}",
                    visibility=(
                        "sample" if index == 1 else "public" if index == 2 else "hidden"
                    ),
                    input_blob=f"data = {data!r}",
                    expected_blob=json.dumps(expected, ensure_ascii=False),
                )
            )
        added += 1
    return added


def main() -> None:
    with SessionLocal.begin() as db:
        added = seed_course_exercises(db)
    print(
        f"Added {added} course exercises. {len(EXERCISES)} course exercises are available."
    )


if __name__ == "__main__":
    main()
