"""Generate practice problems and compute their expected results in Python."""

import json
from collections import Counter
from dataclasses import dataclass
from random import Random
from typing import Callable

TOPIC_SKILLS = {
    "numbers": ("Algorithms", "Edge Cases"),
    "strings": ("Algorithms", "Code Quality", "Edge Cases"),
    "lists": ("Algorithms", "Data Structures", "Time Complexity"),
    "dictionaries": ("Data Structures", "Code Quality", "Time Complexity"),
}

GENERATED_PREFIX = "generated-"


@dataclass(frozen=True)
class Exercise:
    title: str
    statement: str
    cases: list[tuple[str, str]]


def _numbers(rng: Random, difficulty: str):
    limit = rng.randint(2, 9)
    inputs = [
        [],
        [limit, -limit, 0, limit + 1],
        [limit] * 4,
        list(range(-12, 15)),
        [rng.randint(-25, 25) for _ in range(45)],
    ]
    if difficulty == "easy":
        return (
            f"Sum multiples of {limit}",
            f"Return the sum of integers in data divisible by {limit}.",
            inputs,
            lambda data: sum(x for x in data if x % limit == 0),
        )
    if difficulty == "medium":
        return (
            f"Adjacent sums above {limit}",
            f"Count adjacent pairs whose sum is greater than {limit}. Count each adjacent pair once.",
            inputs,
            lambda data: sum(a + b > limit for a, b in zip(data, data[1:])),
        )
    inputs[-1] += list(range(5000))
    return (
        f"Count pairs that sum to {limit}",
        f"Count all index pairs i < j whose values sum to {limit}. Count duplicates at distinct indices separately. Aim for O(n).",
        inputs,
        lambda data: _count_pairs(data, limit),
    )


def _count_pairs(data: list[int], target: int) -> int:
    counts: Counter[int] = Counter()
    pairs = 0
    for value in data:
        pairs += counts[target - value]
        counts[value] += 1
    return pairs


def _strings(rng: Random, difficulty: str):
    alphabet = "aabbccdefgh "
    letter = rng.choice("abcde")
    inputs = [
        "",
        f"{letter.upper()}cab {letter * 3}",
        letter * 10,
        "abC Cba abC",
        "".join(rng.choices(alphabet, k=100)),
    ]
    if difficulty == "easy":
        return (
            f"Count the letter {letter}",
            f"Return the number of occurrences of '{letter}' in data, ignoring case.",
            inputs,
            lambda data: data.lower().count(letter),
        )
    if difficulty == "medium":
        return (
            f"Keep words starting with {letter}",
            f"Split data on whitespace and return the words that start with '{letter}', ignoring case. Preserve original spelling and order.",
            inputs,
            lambda data: [
                word for word in data.split() if word.lower().startswith(letter)
            ],
        )
    return (
        "Longest unique substring",
        "Return the length of the longest contiguous substring with no repeated characters. Case and spaces count as distinct characters. Aim for O(n).",
        inputs,
        _longest_unique,
    )


def _longest_unique(data: str) -> int:
    last: dict[str, int] = {}
    start = longest = 0
    for index, char in enumerate(data):
        start = max(start, last.get(char, -1) + 1)
        last[char] = index
        longest = max(longest, index - start + 1)
    return longest


def _lists(rng: Random, difficulty: str):
    size = rng.randint(2, 5)
    inputs = [
        [],
        [1, 2, 1, 3, 2, 4],
        [8],
        [-1, -1, 0, -1],
        [rng.randint(-9, 9) for _ in range(40)],
    ]
    if difficulty == "easy":
        return (
            f"Take up to {size} items",
            f"Return a list containing the first {size} items in data. Return all items if the list is shorter.",
            inputs,
            lambda data: data[:size],
        )
    if difficulty == "medium":
        return (
            "Remove repeated items",
            "Return a list of the distinct integers in data, in the order they first appeared.",
            inputs,
            lambda data: list(dict.fromkeys(data)),
        )
    return (
        f"Maximum sum over {size} items",
        f"Return the maximum sum of a contiguous window of exactly {size} items. Return None if data is shorter than {size}. Aim for O(n).",
        inputs,
        lambda data: _max_window_sum(data, size),
    )


def _max_window_sum(data: list[int], size: int) -> int | None:
    if len(data) < size:
        return None
    highest = current = sum(data[:size])
    for index in range(size, len(data)):
        current += data[index] - data[index - size]
        highest = max(highest, current)
    return highest


def _dictionaries(rng: Random, difficulty: str):
    words = ["apple", "pear", "orange", "banana", "plum", "peach"]
    threshold = rng.randint(2, 4)
    inputs = [
        [],
        ["pear", "apple", "pear", "plum"],
        ["plum"],
        ["pear", "apple", "pear", "apple"],
        rng.choices(words, k=30),
    ]
    if difficulty == "easy":
        return (
            "Count word frequencies",
            "Return a dictionary mapping each word in data to the number of times it appears.",
            inputs,
            lambda data: dict(Counter(data)),
        )
    if difficulty == "medium":
        return (
            f"Words appearing at least {threshold} times",
            f"Return a sorted list of distinct words that occur at least {threshold} times in data.",
            inputs,
            lambda data: sorted(
                word for word, count in Counter(data).items() if count >= threshold
            ),
        )
    return (
        "Rank words by frequency",
        "Return all distinct words ordered from highest to lowest frequency. Break ties alphabetically. Aim for O(n + k log k), where k is the number of distinct words.",
        inputs,
        _rank_words,
    )


def _rank_words(data: list[str]) -> list[str]:
    counts = Counter(data)
    return sorted(counts, key=lambda word: (-counts[word], word))


GENERATORS: dict[str, Callable] = {
    "numbers": _numbers,
    "strings": _strings,
    "lists": _lists,
    "dictionaries": _dictionaries,
}


def generate_exercise(topic: str, difficulty: str, rng: Random) -> Exercise:
    title, statement, inputs, solve = GENERATORS[topic](rng, difficulty)
    cases = [
        (f"data = {data!r}", json.dumps(solve(data)))
        for data in (inputs[1], inputs[2], inputs[0], *inputs[3:])
    ]
    suffix = "\n\nImplement solve(self, data) in class Solution and return the result."
    return Exercise(title=title, statement=statement + suffix, cases=cases)
