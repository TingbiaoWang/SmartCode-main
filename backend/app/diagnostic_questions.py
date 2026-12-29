"""Canonical questions, reference answers and private diagnostic test cases."""

import json
from dataclasses import dataclass

from .sandbox import ProblemConfig


@dataclass(frozen=True)
class DiagnosticQuestion:
    id: str
    skill: str
    tested_skills: tuple[str, ...]
    difficulty: str
    question: str
    example: str
    method: str
    params: tuple[str, ...]
    reference: str
    cases: tuple[tuple[tuple, object], ...]

    @property
    def starter(self) -> str:
        return f"def {self.method}({', '.join(self.params)}):\n    # Your code here\n    pass\n"

    @property
    def config(self) -> ProblemConfig:
        return ProblemConfig(
            method=self.method, params=list(self.params), entrypoint="function"
        )

    def test_cases(self) -> list[dict]:
        return [
            {
                "case_index": index,
                "input_blob": "\n".join(
                    f"{name} = {value!r}" for name, value in zip(self.params, args)
                ),
                "expected_blob": json.dumps(expected),
            }
            for index, (args, expected) in enumerate(self.cases, 1)
        ]


QUESTIONS = (
    DiagnosticQuestion(
        "d1",
        "Algorithms",
        ("Algorithms", "Edge Cases", "Code Quality"),
        "easy",
        "Return the second-largest distinct integer in nums. Return None if there are fewer than two distinct values.",
        "second_largest([3, 1, 4, 1, 5]) -> 4",
        "second_largest",
        ("nums",),
        "def second_largest(nums):\n    values = sorted(set(nums))\n    return values[-2] if len(values) >= 2 else None",
        (
            (([3, 1, 4, 1, 5],), 4),
            (([4, 4, 2],), 2),
            (([-3, -1, -2],), -2),
            (([],), None),
            (([7, 7],), None),
        ),
    ),
    DiagnosticQuestion(
        "d2",
        "Data Structures",
        ("Data Structures", "Algorithms", "Edge Cases", "Code Quality"),
        "easy",
        "Return the index of the first non-repeating character in s, or -1 if none exists.",
        'first_unique_char("leetcode") -> 0',
        "first_unique_char",
        ("s",),
        "from collections import Counter\n\ndef first_unique_char(s):\n    counts = Counter(s)\n    return next((i for i, c in enumerate(s) if counts[c] == 1), -1)",
        (
            (("leetcode",), 0),
            (("aabb",), -1),
            (("aabcc",), 2),
            (("",), -1),
            (("z",), 0),
        ),
    ),
    DiagnosticQuestion(
        "d3",
        "Edge Cases",
        ("Edge Cases", "Algorithms", "Code Quality"),
        "easy",
        "Return the mean after removing exactly one minimum and one maximum from nums. Return None when fewer than three numbers are provided.",
        "trimmed_mean([1, 2, 3, 4, 5]) -> 3.0",
        "trimmed_mean",
        ("nums",),
        "def trimmed_mean(nums):\n    if len(nums) < 3:\n        return None\n    return (sum(nums) - min(nums) - max(nums)) / (len(nums) - 2)",
        (
            (([1, 2, 3, 4, 5],), 3.0),
            (([2, 2, 2],), 2.0),
            (([-4, -2, 4],), -2.0),
            (([1, 2],), None),
            (([1, 1, 3, 5, 5],), 3.0),
        ),
    ),
    DiagnosticQuestion(
        "d4",
        "Code Quality",
        ("Code Quality", "Algorithms", "Data Structures"),
        "easy",
        "Return a dictionary mapping each word in words to its number of vowels (a, e, i, o, u, case-insensitive).",
        'count_vowels_in_words(["Hello", "Sky"]) -> {"Hello": 2, "Sky": 0}',
        "count_vowels_in_words",
        ("words",),
        "def count_vowels_in_words(words):\n    return {word: sum(c.lower() in 'aeiou' for c in word) for word in words}",
        (
            ((["Hello", "Sky"],), {"Hello": 2, "Sky": 0}),
            (([],), {}),
            ((["AEIOU", ""],), {"AEIOU": 5, "": 0}),
            ((["a", "a", "bbb"],), {"a": 1, "bbb": 0}),
        ),
    ),
    DiagnosticQuestion(
        "d5",
        "Time Complexity",
        ("Time Complexity", "Algorithms", "Data Structures", "Edge Cases"),
        "medium",
        "Return True if two different indices in nums have values that sum to target. Use a solution faster than O(n²).",
        "has_pair_with_sum([1, 2, 4, 4], 8) -> True",
        "has_pair_with_sum",
        ("nums", "target"),
        "def has_pair_with_sum(nums, target):\n    seen = set()\n    for value in nums:\n        if target - value in seen:\n            return True\n        seen.add(value)\n    return False",
        (
            (([1, 2, 4, 4], 8), True),
            (([4], 8), False),
            (([], 0), False),
            (([-2, 5, 7], 3), True),
            (([1, 2, 3], 12), False),
            ((list(range(12000)), -1), False),
        ),
    ),
)
