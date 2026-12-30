"""Short Python lessons used by the course page and practice generator."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Lesson:
    id: str
    title: str
    explanation: str
    example: str
    practice_topic: str | None = None


LESSONS = (
    Lesson(
        "basics",
        "Variables and types",
        "Python variables refer to values. Common types include int, float, str and bool. Use type() to inspect a value and int() or str() to convert it.",
        "price = 12\nquantity = 3\ntotal = price * quantity\nprint(total)  # 36",
        "numbers",
    ),
    Lesson(
        "conditions",
        "Conditions and loops",
        "if chooses a branch based on a condition. A for loop visits items in a sequence, while a while loop repeats until its condition is false. Use % to test divisibility.",
        "for number in range(1, 7):\n    if number % 2 == 0:\n        print(number)",
        "conditions",
    ),
    Lesson(
        "functions",
        "Functions",
        "Define a reusable function with def. Parameters are inputs, and return passes a result back to the caller. Keep each function focused on one task.",
        "def square(number):\n    return number * number\n\nprint(square(5))  # 25",
        "functions",
    ),
    Lesson(
        "strings",
        "Strings",
        "Strings are immutable sequences of characters. Indexing and slicing extract parts; lower(), split() and join() transform text. Check empty strings before using an index.",
        "text = 'Learning Python'\nwords = text.lower().split()\nprint(words)  # ['learning', 'python']",
        "strings",
    ),
    Lesson(
        "lists",
        "Lists and tuples",
        "Lists store ordered, mutable collections. Tuples are immutable. Iterate with for, use enumerate when you need the index, and use slices to take a subsequence.",
        "scores = [7, 4, 9]\nfor index, score in enumerate(scores):\n    print(index, score)",
        "lists",
    ),
    Lesson(
        "dictionaries",
        "Dictionaries and sets",
        "A dictionary maps unique keys to values. A set stores unique elements and supports fast membership checks. Use dict.get() to give a missing key a default value.",
        "counts = {}\nfor word in ['cat', 'dog', 'cat']:\n    counts[word] = counts.get(word, 0) + 1\nprint(counts)",
        "dictionaries",
    ),
    Lesson(
        "exceptions",
        "Errors and exceptions",
        "Use try and except to handle expected runtime errors. Catch specific exceptions and keep the protected code small. Invalid input should have a clear, intentional outcome.",
        "def parse_number(text):\n    try:\n        return int(text)\n    except ValueError:\n        return None",
        "exceptions",
    ),
    Lesson(
        "classes",
        "Classes and objects",
        "A class groups state and behavior. __init__ initializes an instance, and self identifies the current object. Methods can read or update instance attributes.",
        "class Counter:\n    def __init__(self):\n        self.value = 0\n\n    def increment(self):\n        self.value += 1",
        "classes",
    ),
    Lesson(
        "algorithms",
        "Algorithms and complexity",
        "Describe the steps for solving a problem and consider how they scale. A single pass over n items is O(n); nested loops can be O(n²). Use sets and dictionaries to reduce repeated searches.",
        "def contains_duplicate(items):\n    seen = set()\n    for item in items:\n        if item in seen:\n            return True\n        seen.add(item)\n    return False",
        "algorithms",
    ),
)

LESSONS_BY_ID = {lesson.id: lesson for lesson in LESSONS}
