"""Shared definition for fixed curriculum exercises."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Exercise:
    slug: str
    title: str
    difficulty: str
    statement: str
    lesson: str
    skills: tuple[str, ...]
    solution: str
    cases: tuple[tuple[object, object], ...]
