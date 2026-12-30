"""Generate practice problems and compute their expected results in Python."""

import json
import logging
from collections import Counter
from dataclasses import dataclass
from random import Random
from typing import Callable

from .llm import client as llm_client

log = logging.getLogger(__name__)

TOPIC_SKILLS = {
    "numbers": ("Algorithms", "Edge Cases"),
    "strings": ("Algorithms", "Code Quality", "Edge Cases"),
    "lists": ("Algorithms", "Data Structures", "Time Complexity"),
    "dictionaries": ("Data Structures", "Code Quality", "Time Complexity"),
    "conditions": ("Algorithms", "Edge Cases"),
    "functions": ("Code Quality", "Algorithms"),
    "exceptions": ("Edge Cases", "Code Quality"),
    "classes": ("Code Quality", "Data Structures"),
    "algorithms": ("Algorithms", "Time Complexity", "Data Structures"),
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


def _conditions(rng: Random, difficulty: str):
    limit = rng.randint(1, 9)
    inputs = [
        [],
        [limit - 1, limit, limit + 1, -limit],
        [limit],
        [limit + 1] * 3,
        [rng.randint(-10, 15) for _ in range(20)],
    ]
    if difficulty == "easy":
        return (
            f"Count values above {limit}",
            f"Use a loop and conditional to count integers strictly greater than {limit}.",
            inputs,
            lambda data: sum(value > limit for value in data),
        )
    if difficulty == "medium":
        return (
            f"Classify values around {limit}",
            f"Return a list containing 'below', 'equal', or 'above' for each integer compared with {limit}, in input order.",
            inputs,
            lambda data: [
                "below" if value < limit else "equal" if value == limit else "above"
                for value in data
            ],
        )
    return (
        f"Longest run above {limit}",
        f"Return the length of the longest consecutive run of integers strictly greater than {limit}. Return 0 if there is no such run.",
        inputs,
        lambda data: _longest_run(data, limit),
    )


def _longest_run(data, limit):
    best = current = 0
    for value in data:
        current = current + 1 if value > limit else 0
        best = max(best, current)
    return best


def _functions(rng: Random, difficulty: str):
    factor = rng.randint(2, 6)
    inputs = [
        [],
        [0, 1, -3, factor],
        [factor],
        [-12, 12, 7],
        [rng.randint(-30, 30) for _ in range(20)],
    ]
    if difficulty == "easy":
        return (
            f"Reusable multiplication by {factor}",
            f"Define a helper function with one parameter that returns its value multiplied by {factor}. Return the results of calling it on every integer.",
            inputs,
            lambda data: [value * factor for value in data],
        )
    if difficulty == "medium":
        return (
            "Apply a digit-sum helper",
            "Define a reusable helper that returns the sum of digits of an integer's absolute value. Return the helper's result for each input integer.",
            inputs,
            lambda data: [
                sum(int(digit) for digit in str(abs(value))) for value in data
            ],
        )
    return (
        f"Compose two helper functions with {factor}",
        f"Write two reusable helpers: multiply an integer by {factor}, then take the sum of the digits of its absolute value. Compose the helpers and return the sum of their results for all input integers.",
        inputs,
        lambda data: sum(
            sum(int(digit) for digit in str(abs(value * factor))) for value in data
        ),
    )


def _parse_integer(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def _exceptions(rng: Random, difficulty: str):
    values = [
        [],
        ["12", "bad", "-2", "0"],
        [""],
        [" 5 ", "2.5", "-7"],
        [str(rng.randint(-10, 10)), "NaN", "7"],
    ]
    if difficulty == "easy":
        return (
            "Safely parse integers",
            "Convert each input string to an integer using int. Catch invalid conversions and put None in their place. Preserve order.",
            values,
            lambda data: [_parse_integer(value) for value in data],
        )
    if difficulty == "medium":
        inputs = [
            [],
            [[8, 2], [3, 0], [-5, 2]],
            [[0, 4]],
            [[7, -2], [2, 0]],
            [[rng.randint(-10, 10), rng.randint(-2, 2)] for _ in range(10)],
        ]
        return (
            "Handle division errors",
            "Each input item is a pair of integers. Divide the first by the second using / and catch division by zero, returning None for that pair. Preserve order.",
            inputs,
            lambda data: [a / b if b else None for a, b in data],
        )
    return (
        "Summarize valid and invalid integers",
        "Try converting each input string using int. Return a dictionary with 'total' equal to the sum of all valid integers and 'invalid' equal to the list of zero-based indices of failed conversions.",
        values,
        _conversion_summary,
    )


def _conversion_summary(data):
    total = 0
    invalid = []
    for index, value in enumerate(data):
        parsed = _parse_integer(value)
        if parsed is None:
            invalid.append(index)
        else:
            total += parsed
    return {"total": total, "invalid": invalid}


def _classes(rng: Random, difficulty: str):
    start = rng.randint(2, 8)
    if difficulty == "easy":
        inputs = [
            [],
            ["inc", "inc", "dec", "reset", "inc"],
            ["dec"],
            ["reset", "dec"],
            rng.choices(["inc", "dec", "reset"], k=12),
        ]
        return (
            f"Counter class starting at {start}",
            f"Create a Counter class whose value starts at {start}. Its methods increment, decrement, or reset to {start}. Process the input commands 'inc', 'dec', and 'reset' and return the final value.",
            inputs,
            lambda data: _counter_value(data, start),
        )
    if difficulty == "medium":
        inputs = [
            [],
            [["deposit", 5], ["withdraw", 2], ["withdraw", 99]],
            [["withdraw", 1]],
            [["deposit", 0], ["withdraw", start]],
            [
                [rng.choice(["deposit", "withdraw"]), rng.randint(0, 12)]
                for _ in range(12)
            ],
        ]
        return (
            f"Bank account starting at {start}",
            f"Create an Account class with initial balance {start}. Each command contains 'deposit' or 'withdraw' and a nonnegative amount. Reject withdrawals greater than the balance. Return the final balance.",
            inputs,
            lambda data: _account_balance(data, start),
        )
    inputs = [
        [],
        [["add", "pen", 5], ["remove", "pen", 2], ["remove", "pen", 99]],
        [["remove", "book", 1]],
        [["add", "book", 3], ["remove", "book", 3]],
        [
            [
                rng.choice(["add", "remove"]),
                rng.choice(["pen", "book"]),
                rng.randint(1, 6),
            ]
            for _ in range(15)
        ],
    ]
    return (
        "Inventory class",
        "Create an Inventory class to manage stock. Process commands [operation, item, positive quantity], where operation is 'add' or 'remove'. Start empty, ignore removals exceeding stock, and return a dictionary of items with positive remaining quantities.",
        inputs,
        _inventory_stock,
    )


def _counter_value(data, start):
    value = start
    for command in data:
        value = start if command == "reset" else value + (1 if command == "inc" else -1)
    return value


def _account_balance(data, start):
    balance = start
    for command, amount in data:
        if command == "deposit":
            balance += amount
        elif amount <= balance:
            balance -= amount
    return balance


def _inventory_stock(data):
    stock = {}
    for command, item, quantity in data:
        if command == "add":
            stock[item] = stock.get(item, 0) + quantity
        elif quantity <= stock.get(item, 0):
            stock[item] -= quantity
    return {item: quantity for item, quantity in stock.items() if quantity > 0}


def _algorithms(rng: Random, difficulty: str):
    if difficulty == "easy":
        inputs = [
            [],
            [3, 1, 3, 1],
            [4],
            [1, 2, 3],
            [rng.randint(0, 8) for _ in range(18)],
        ]
        return (
            "First repeated value",
            "Return the first integer encountered for a second time while scanning from left to right, or None if none repeats. Aim for O(n).",
            inputs,
            _first_repeated,
        )
    if difficulty == "medium":
        inputs = [
            [[], 1],
            [[-4, 0, 3, 7], 3],
            [[5], 5],
            [[1, 3, 8], 2],
            [sorted(rng.sample(range(100), 20)), 42],
        ]
        return (
            "Binary search for a target",
            "The input is [sorted list of distinct integers, target]. Return the index of the target, or -1 if it is absent. Use binary search in O(log n).",
            inputs,
            lambda data: data[0].index(data[1]) if data[1] in data[0] else -1,
        )
    target = rng.randint(-3, 4)
    inputs = [
        [],
        [target, 0, -target, target],
        [target],
        [0, 0, 0],
        [rng.randint(-8, 8) for _ in range(100)],
    ]
    return (
        f"Count subarrays summing to {target}",
        f"Return the number of nonempty contiguous subarrays with sum exactly {target}. Aim for O(n) using prefix sums.",
        inputs,
        lambda data: _count_subarrays(data, target),
    )


def _first_repeated(data):
    seen = set()
    for value in data:
        if value in seen:
            return value
        seen.add(value)
    return None


def _count_subarrays(data, target):
    counts = Counter({0: 1})
    total = result = 0
    for value in data:
        total += value
        result += counts[total - target]
        counts[total] += 1
    return result


GENERATORS: dict[str, Callable] = {
    "numbers": _numbers,
    "strings": _strings,
    "lists": _lists,
    "dictionaries": _dictionaries,
    "conditions": _conditions,
    "functions": _functions,
    "exceptions": _exceptions,
    "classes": _classes,
    "algorithms": _algorithms,
}


def generate_exercise(topic: str, difficulty: str, rng: Random) -> Exercise:
    title, statement, inputs, solve = GENERATORS[topic](rng, difficulty)
    cases = [
        (f"data = {data!r}", json.dumps(solve(data)))
        for data in (inputs[1], inputs[2], inputs[0], *inputs[3:])
    ]
    suffix = "\n\nImplement solve(self, data) in class Solution and return the result."
    return Exercise(title=title, statement=statement + suffix, cases=cases)


def select_personalized_exercise(
    topic: str, difficulty: str, scores: dict[str, int], rng: Random
) -> tuple[Exercise, str, str]:
    """Let Gemini select a practice variant while retaining verified test cases."""
    candidates = [generate_exercise(topic, difficulty, rng) for _ in range(3)]
    fallback = f"Practice {topic} at {difficulty} level to strengthen {', '.join(TOPIC_SKILLS[topic])}."
    if llm_client.is_available():
        try:
            result = llm_client.call_json(
                system="Select one Python practice exercise for this student's skill profile. Choose only a supplied candidate; do not change its requirements or reveal a solution. Return JSON with an integer candidate_index (0-based) and a short reason.",
                user=json.dumps(
                    {
                        "topic": topic,
                        "difficulty": difficulty,
                        "skill_scores": scores,
                        "candidates": [
                            {
                                "index": i,
                                "title": exercise.title,
                                "statement": exercise.statement,
                            }
                            for i, exercise in enumerate(candidates)
                        ],
                    }
                ),
                max_tokens=300,
            )
            index = result.get("candidate_index")
            reason = result.get("reason")
            if (
                type(index) is int
                and 0 <= index < len(candidates)
                and isinstance(reason, str)
                and reason.strip()
            ):
                return candidates[index], "generated-ai", reason.strip()[:500]
        except Exception as exc:
            log.warning("AI practice selection unavailable: %s", exc)
    return candidates[0], "generated", fallback
