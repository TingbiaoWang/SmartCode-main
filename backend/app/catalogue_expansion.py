"""Curriculum exercises with independently specified test cases."""

from textwrap import dedent

from . import (
    catalogue_algorithms,
    catalogue_applied,
    catalogue_basics,
    catalogue_structures,
)
from .catalogue_types import Exercise

STARTER = "class Solution:\n    def solve(self, data):\n        # Write your solution here\n        pass\n"

EXERCISES = (
    Exercise(
        "course-digit-sum",
        "Sum of digits",
        "easy",
        "Return the sum of the decimal digits of the absolute value of integer data.",
        "conditions",
        ("Algorithms", "Edge Cases"),
        "return sum(int(digit) for digit in str(abs(data)))",
        ((1234, 10), (-405, 9), (0, 0), (9, 9), (999999, 54)),
    ),
    Exercise(
        "course-count-even",
        "Count even numbers",
        "easy",
        "Return the number of even integers in list data, including zero and negative even integers.",
        "conditions",
        ("Algorithms", "Edge Cases"),
        "return sum(value % 2 == 0 for value in data)",
        (([1, 2, 3, 4], 2), ([0, -2, -3], 2), ([], 0), ([1, 3, 5], 0), ([2, 2, 2], 3)),
    ),
    Exercise(
        "course-min-max",
        "Find both extremes",
        "easy",
        "Return [smallest, largest] for the integer list data, or [] when it is empty.",
        "lists",
        ("Algorithms", "Data Structures", "Edge Cases"),
        "return [min(data), max(data)] if data else []",
        (
            ([5, 1, 3], [1, 5]),
            ([-5, -2, -9], [-9, -2]),
            ([], []),
            ([7], [7, 7]),
            ([2, 2, 2], [2, 2]),
        ),
    ),
    Exercise(
        "course-reverse-word-order",
        "Reverse word order",
        "easy",
        "Split string data on whitespace, reverse the word order, and join the words with single spaces. Keep the spelling of each word unchanged.",
        "strings",
        ("Algorithms", "Code Quality"),
        "return ' '.join(reversed(data.split()))",
        (
            ("Python is fun", "fun is Python"),
            ("  one  two ", "two one"),
            ("", ""),
            ("   ", ""),
            ("hello", "hello"),
        ),
    ),
    Exercise(
        "course-character-counts",
        "Classify characters",
        "easy",
        "Return [letters, digits, other] for string data. Use Python's isalpha() and isdigit(); every remaining character belongs to other.",
        "strings",
        ("Algorithms", "Code Quality", "Edge Cases"),
        "letters = sum(char.isalpha() for char in data)\ndigits = sum(char.isdigit() for char in data)\nreturn [letters, digits, len(data) - letters - digits]",
        (
            ("aB12!", [2, 2, 1]),
            ("abc 99?", [3, 2, 2]),
            ("", [0, 0, 0]),
            ("中文5", [2, 1, 0]),
            ("...", [0, 0, 3]),
        ),
    ),
    Exercise(
        "course-list-intersection",
        "Ordered list intersection",
        "easy",
        "data contains two lists of integers. Return their common values once each, in the order they first appear in the first list.",
        "dictionaries",
        ("Data Structures", "Algorithms", "Edge Cases"),
        "first, second = data\nallowed = set(second)\nreturn list(dict.fromkeys(value for value in first if value in allowed))",
        (
            (([3, 1, 3, 2], [2, 3]), [3, 2]),
            (([1, 2], [2, 1]), [1, 2]),
            (([], [1]), []),
            (([5], []), []),
            (([-1, 0, -1], [-1]), [-1]),
        ),
    ),
    Exercise(
        "course-parse-integers",
        "Parse integer values",
        "easy",
        "data is a list of strings. Convert each string using int(); skip invalid values and return the valid integers in the original order.",
        "exceptions",
        ("Code Quality", "Edge Cases"),
        "result = []\nfor value in data:\n    try:\n        result.append(int(value))\n    except ValueError:\n        continue\nreturn result",
        (
            (["4", "bad", "-2"], [4, -2]),
            ([" 7 ", "2.5", "+3"], [7, 3]),
            ([], []),
            (["", "?"], []),
            (["0", "00"], [0, 0]),
        ),
    ),
    Exercise(
        "course-prefix-totals",
        "Running totals",
        "easy",
        "Return a list in which element i equals the sum of data[0] through data[i]. data is a list of integers.",
        "lists",
        ("Algorithms", "Data Structures"),
        "total = 0\nresult = []\nfor value in data:\n    total += value\n    result.append(total)\nreturn result",
        (
            ([1, 2, 3], [1, 3, 6]),
            ([5, -2, 4], [5, 3, 7]),
            ([], []),
            ([4], [4]),
            ([0, 0, -3], [0, 0, -3]),
        ),
    ),
    Exercise(
        "course-range-sums",
        "Range sum queries",
        "medium",
        "data contains an integer list and a list of inclusive [left, right] index queries. Return the sum for each valid query in order. Aim to avoid rescanning the list for every query.",
        "algorithms",
        ("Algorithms", "Time Complexity", "Data Structures"),
        "nums, queries = data\nprefix = [0]\nfor value in nums:\n    prefix.append(prefix[-1] + value)\nreturn [prefix[right + 1] - prefix[left] for left, right in queries]",
        (
            (([1, 2, 3, 4], [[0, 2], [1, 3]]), [6, 9]),
            (([-2, 5, -1], [[0, 2]]), [2]),
            (([], []), []),
            (([9], [[0, 0]]), [9]),
            (([1, 3, 5], [[1, 1], [0, 2]]), [3, 9]),
        ),
    ),
    Exercise(
        "course-merge-intervals",
        "Merge overlapping intervals",
        "medium",
        "data is a list of closed integer intervals [start, end]. Merge all overlapping intervals, including intervals that touch at an endpoint, and return them sorted by start.",
        "algorithms",
        ("Algorithms", "Edge Cases", "Time Complexity"),
        "merged = []\nfor start, end in sorted(data):\n    if merged and start <= merged[-1][1]:\n        merged[-1][1] = max(merged[-1][1], end)\n    else:\n        merged.append([start, end])\nreturn merged",
        (
            ([[1, 3], [2, 6], [8, 10]], [[1, 6], [8, 10]]),
            ([[4, 5], [1, 4]], [[1, 5]]),
            ([], []),
            ([[2, 7], [3, 4]], [[2, 7]]),
            ([[-3, -1], [0, 2]], [[-3, -1], [0, 2]]),
        ),
    ),
    Exercise(
        "course-group-records",
        "Group records by category",
        "medium",
        "data is a list of [category, integer] pairs. Return a dictionary mapping each category to the sum of its values.",
        "dictionaries",
        ("Data Structures", "Code Quality", "Algorithms"),
        "totals = {}\nfor category, value in data:\n    totals[category] = totals.get(category, 0) + value\nreturn totals",
        (
            ([["a", 2], ["b", 4], ["a", 3]], {"a": 5, "b": 4}),
            ([["x", -2], ["x", 2]], {"x": 0}),
            ([], {}),
            ([["", 8]], {"": 8}),
            ([["b", 0], ["a", -1]], {"b": 0, "a": -1}),
        ),
    ),
    Exercise(
        "course-increasing-run",
        "Longest increasing run",
        "medium",
        "Return the length of the longest strictly increasing contiguous segment in integer list data. Return zero for an empty list.",
        "lists",
        ("Algorithms", "Time Complexity", "Edge Cases"),
        "if not data:\n    return 0\ncurrent = best = 1\nfor previous, value in zip(data, data[1:]):\n    current = current + 1 if previous < value else 1\n    best = max(best, current)\nreturn best",
        (
            ([1, 2, 3, 1, 2], 3),
            ([3, 2, 1], 1),
            ([], 0),
            ([2, 2, 3], 2),
            ([-3, -2, -1, 0], 4),
        ),
    ),
    Exercise(
        "course-subarray-sum",
        "Count subarrays with target sum",
        "hard",
        "data contains [nums, target]. Count all nonempty contiguous subarrays with sum equal to target; nums may contain negative integers. Aim for O(n).",
        "algorithms",
        ("Algorithms", "Data Structures", "Time Complexity"),
        "nums, target = data\ncounts = {0: 1}\ntotal = result = 0\nfor value in nums:\n    total += value\n    result += counts.get(total - target, 0)\n    counts[total] = counts.get(total, 0) + 1\nreturn result",
        (
            (([1, 1, 1], 2), 2),
            (([1, -1, 0], 0), 3),
            (([], 0), 0),
            (([0, 0, 0], 0), 6),
            (([2, -2, 2], 2), 3),
        ),
    ),
    Exercise(
        "course-minimum-jumps",
        "Minimum jumps to the end",
        "hard",
        "data is a list of nonnegative integers. Each value is the maximum forward jump from that index. Return the minimum jumps from first to last, or -1 if unreachable. For zero or one element return 0.",
        "algorithms",
        ("Algorithms", "Edge Cases", "Time Complexity"),
        "jumps = end = farthest = 0\nfor index in range(len(data) - 1):\n    farthest = max(farthest, index + data[index])\n    if index == end:\n        if farthest == end:\n            return -1\n        jumps += 1\n        end = farthest\n        if end >= len(data) - 1:\n            return jumps\nreturn jumps",
        (
            ([2, 3, 1, 1, 4], 2),
            ([3, 2, 1, 0, 4], -1),
            ([], 0),
            ([0], 0),
            ([1, 1, 1, 1], 3),
        ),
    ),
    Exercise(
        "course-maximum-product-subarray",
        "Maximum product subarray",
        "hard",
        "Return the maximum product of a nonempty contiguous subarray in integer list data. Return 0 if the list is empty. Aim for O(n).",
        "algorithms",
        ("Algorithms", "Edge Cases", "Time Complexity"),
        "if not data:\n    return 0\nlow = high = best = data[0]\nfor value in data[1:]:\n    candidates = (value, low * value, high * value)\n    low, high = min(candidates), max(candidates)\n    best = max(best, high)\nreturn best",
        (([2, 3, -2, 4], 6), ([-2, 0, -1], 0), ([], 0), ([-2, 3, -4], 24), ([-3], -3)),
    ),
) + (
    catalogue_basics.EXERCISES
    + catalogue_structures.EXERCISES
    + catalogue_algorithms.EXERCISES
    + catalogue_applied.EXERCISES
)


def reference_code(exercise: Exercise) -> str:
    solution = dedent(exercise.solution).strip("\n")
    body = "\n".join(f"        {line}" for line in solution.splitlines())
    return f"class Solution:\n    def solve(self, data):\n{body}\n"
