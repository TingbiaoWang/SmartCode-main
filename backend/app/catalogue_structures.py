"""Lists, dictionaries, sets and matrix practice."""

from .catalogue_types import Exercise

COLLECTION_SKILLS = ("Data Structures", "Algorithms", "Edge Cases")
EFFICIENCY_SKILLS = ("Data Structures", "Algorithms", "Time Complexity")

EXERCISES = (
    Exercise(
        "course-distinct-preserve-order",
        "Keep first occurrences",
        "easy",
        "Remove repeated integers from list data, preserving the order of their first occurrence.",
        "lists",
        COLLECTION_SKILLS,
        "return list(dict.fromkeys(data))",
        (
            ([4, 2, 4, 1, 2], [4, 2, 1]),
            ([1, 1], [1]),
            ([], []),
            ([-1, 0, -1], [-1, 0]),
            ([3, 2, 1], [3, 2, 1]),
        ),
    ),
    Exercise(
        "course-sorted-union",
        "Sorted union of lists",
        "easy",
        "data contains two integer lists. Return all distinct values appearing in either list, sorted in ascending order.",
        "dictionaries",
        COLLECTION_SKILLS,
        "first, second = data\nreturn sorted(set(first) | set(second))",
        (
            ([[3, 1], [2, 3]], [1, 2, 3]),
            ([[], [4, 4]], [4]),
            ([[], []], []),
            ([[-2, 0], [-3]], [-3, -2, 0]),
            ([[1], [1]], [1]),
        ),
    ),
    Exercise(
        "course-exclusive-values",
        "Values belonging to exactly one list",
        "easy",
        "data contains two integer lists. Return sorted distinct values present in exactly one of the lists, ignoring multiplicity.",
        "dictionaries",
        COLLECTION_SKILLS,
        "first, second = data\nreturn sorted(set(first) ^ set(second))",
        (
            ([[1, 2, 2], [2, 3]], [1, 3]),
            ([[], [5, 5]], [5]),
            ([[], []], []),
            ([[1], [1]], []),
            ([[-2, 0], [0, 4]], [-2, 4]),
        ),
    ),
    Exercise(
        "course-multiset-intersection",
        "Intersection with repetitions",
        "medium",
        "data contains two integer lists. Return their multiset intersection sorted ascending, including each value as many times as it appears in both lists.",
        "dictionaries",
        COLLECTION_SKILLS,
        "from collections import Counter\nfirst, second = data\nreturn sorted((Counter(first) & Counter(second)).elements())",
        (
            ([[1, 1, 2], [1, 1, 1, 3]], [1, 1]),
            ([[2, 1, 2], [2, 1]], [1, 2]),
            ([[], [1]], []),
            ([[5], []], []),
            ([[-1, -1], [-1]], [-1]),
        ),
    ),
    Exercise(
        "course-count-target",
        "Count a target value",
        "easy",
        "data is [values, target]. Return how many times the integer target occurs in the list values.",
        "lists",
        COLLECTION_SKILLS,
        "values, target = data\nreturn values.count(target)",
        (
            ([[1, 2, 1, 3], 1], 2),
            ([[3, 3], 3], 2),
            ([[], 9], 0),
            ([[5, 1], 0], 0),
            ([[-2, 0, -2], -2], 2),
        ),
    ),
    Exercise(
        "course-remove-target",
        "Remove occurrences of a value",
        "easy",
        "data is [values, target]. Return a new list containing all integers except target, preserving order and other duplicates.",
        "lists",
        COLLECTION_SKILLS,
        "values, target = data\nreturn [value for value in values if value != target]",
        (
            ([[1, 2, 1, 3], 1], [2, 3]),
            ([[1, 1], 1], []),
            ([[], 9], []),
            ([[5, 1], 0], [5, 1]),
            ([[-2, 0, 0], -2], [0, 0]),
        ),
    ),
    Exercise(
        "course-swap-neighbors",
        "Swap neighboring items in pairs",
        "easy",
        "Swap elements at positions 0 and 1, 2 and 3, and so on in list data. Preserve an unmatched final element.",
        "lists",
        COLLECTION_SKILLS,
        "result = list(data)\nfor index in range(0, len(result) - 1, 2):\n    result[index], result[index + 1] = result[index + 1], result[index]\nreturn result",
        (
            ([1, 2, 3, 4], [2, 1, 4, 3]),
            ([1, 2, 3], [2, 1, 3]),
            ([], []),
            ([7], [7]),
            ([0, 0, -1], [0, 0, -1]),
        ),
    ),
    Exercise(
        "course-interleave-lists",
        "Interleave two lists",
        "easy",
        "data contains two integer lists. Alternate items from the first and second lists, starting with the first. Append any remaining items.",
        "lists",
        COLLECTION_SKILLS,
        """
        first, second = data
        result = []
        for index in range(max(len(first), len(second))):
            if index < len(first):
                result.append(first[index])
            if index < len(second):
                result.append(second[index])
        return result
        """,
        (
            ([[1, 2], [3, 4]], [1, 3, 2, 4]),
            ([[1, 2, 3], [4]], [1, 4, 2, 3]),
            ([[], [5, 6]], [5, 6]),
            ([[], []], []),
            ([[7], [8, 9, 0]], [7, 8, 9, 0]),
        ),
    ),
    Exercise(
        "course-list-chunks",
        "Split a list into chunks",
        "easy",
        "data is [values, size], with positive integer size. Return consecutive sublists of at most size items; only the final chunk may be shorter.",
        "lists",
        COLLECTION_SKILLS,
        "values, size = data\nreturn [values[index:index + size] for index in range(0, len(values), size)]",
        (
            ([[1, 2, 3, 4, 5], 2], [[1, 2], [3, 4], [5]]),
            ([[1, 2], 1], [[1], [2]]),
            ([[], 3], []),
            ([[4], 8], [[4]]),
            ([[1, 2, 3, 4], 4], [[1, 2, 3, 4]]),
        ),
    ),
    Exercise(
        "course-flatten-one-level",
        "Flatten nested lists once",
        "easy",
        "data is a list of lists of integers. Return a flat list by concatenating the inner lists in their original order.",
        "lists",
        COLLECTION_SKILLS,
        "return [item for group in data for item in group]",
        (
            ([[1, 2], [3]], [1, 2, 3]),
            ([[], [4], []], [4]),
            ([], []),
            ([[], []], []),
            ([[-1, 0], [2, 2]], [-1, 0, 2, 2]),
        ),
    ),
    Exercise(
        "course-adjacent-differences",
        "Differences between adjacent values",
        "easy",
        "Return [data[1]-data[0], data[2]-data[1], ...] for integer list data. Lists with fewer than two elements produce [].",
        "lists",
        COLLECTION_SKILLS,
        "return [current - previous for previous, current in zip(data, data[1:])]",
        (
            ([3, 7, 2], [4, -5]),
            ([1, 1, 1], [0, 0]),
            ([], []),
            ([4], []),
            ([-2, -5, 0], [-3, 5]),
        ),
    ),
    Exercise(
        "course-matching-positions",
        "Indices with matching values",
        "easy",
        "data contains two integer lists, possibly of different lengths. Return all zero-based indices where both lists have equal values.",
        "lists",
        COLLECTION_SKILLS,
        "first, second = data\nreturn [index for index, (a, b) in enumerate(zip(first, second)) if a == b]",
        (
            ([[1, 2, 3], [1, 9, 3]], [0, 2]),
            ([[1, 2], [1]], [0]),
            ([[], [1]], []),
            ([[1], [2]], []),
            ([[5, 5], [5, 5, 5]], [0, 1]),
        ),
    ),
    Exercise(
        "course-negative-partition",
        "Stable negative partition",
        "easy",
        "Return a reordered integer list with all negative values first, then all nonnegative values, preserving relative order inside each group.",
        "lists",
        COLLECTION_SKILLS,
        "return [value for value in data if value < 0] + [value for value in data if value >= 0]",
        (
            ([3, -1, 0, -4, 2], [-1, -4, 3, 0, 2]),
            ([-2, -3], [-2, -3]),
            ([], []),
            ([0, 1], [0, 1]),
            ([2, -2, 2], [-2, 2, 2]),
        ),
    ),
    Exercise(
        "course-parity-partition",
        "Separate even and odd values",
        "easy",
        "Return [even_values, odd_values] from integer list data. Preserve order within each list; zero and negative integers follow normal parity.",
        "lists",
        COLLECTION_SKILLS,
        "return [[value for value in data if value % 2 == 0], [value for value in data if value % 2 != 0]]",
        (
            ([1, 2, 3, 4], [[2, 4], [1, 3]]),
            ([-3, 0, -2], [[0, -2], [-3]]),
            ([], [[], []]),
            ([2], [[2], []]),
            ([5, 7], [[], [5, 7]]),
        ),
    ),
    Exercise(
        "course-most-frequent-number",
        "Most frequent integer",
        "easy",
        "Return the most frequent integer in list data, choosing the smallest value if frequencies tie. Return None for an empty list.",
        "dictionaries",
        COLLECTION_SKILLS,
        "from collections import Counter\ncounts = Counter(data)\nreturn min(counts, key=lambda value: (-counts[value], value)) if counts else None",
        (
            ([8, 3, 8], 8),
            ([7, 2, 7, 2], 2),
            ([], None),
            ([-4, -1, -4, -1], -4),
            ([6], 6),
        ),
    ),
    Exercise(
        "course-last-word-positions",
        "Last index of each word",
        "easy",
        "Given a list of strings, return a dictionary mapping each distinct string to its last zero-based index in the list.",
        "dictionaries",
        COLLECTION_SKILLS,
        "return {word: index for index, word in enumerate(data)}",
        (
            (["a", "b", "a"], {"a": 2, "b": 1}),
            (["x", "x"], {"x": 1}),
            ([], {}),
            ([""], {"": 0}),
            (["A", "a"], {"A": 0, "a": 1}),
        ),
    ),
    Exercise(
        "course-group-by-value",
        "Group dictionary keys by value",
        "medium",
        "data is a dictionary with string keys and string values. Return a dictionary mapping each value to a lexicographically sorted list of keys with that value.",
        "dictionaries",
        COLLECTION_SKILLS,
        """
        groups = {}
        for key, value in data.items():
            groups.setdefault(value, []).append(key)
        return {value: sorted(keys) for value, keys in groups.items()}
        """,
        (
            ({"b": "x", "a": "x", "c": "y"}, {"x": ["a", "b"], "y": ["c"]}),
            ({"c": "one"}, {"one": ["c"]}),
            ({}, {}),
            ({"": "z"}, {"z": [""]}),
            ({"B": "x", "a": "x"}, {"x": ["B", "a"]}),
        ),
    ),
    Exercise(
        "course-inventory-remaining",
        "Calculate remaining stock",
        "medium",
        "data is [inventory, orders], dictionaries of nonnegative quantities indexed by item name. Return remaining quantities for inventory items only, clamped at zero after subtracting orders.",
        "dictionaries",
        COLLECTION_SKILLS,
        "inventory, orders = data\nreturn {item: max(0, quantity - orders.get(item, 0)) for item, quantity in inventory.items()}",
        (
            ([{"a": 5, "b": 2}, {"a": 3}], {"a": 2, "b": 2}),
            ([{"a": 2}, {"a": 5, "c": 1}], {"a": 0}),
            ([{}, {"a": 1}], {}),
            ([{"a": 0}, {}], {"a": 0}),
            ([{"x": 4}, {"x": 4}], {"x": 0}),
        ),
    ),
    Exercise(
        "course-add-dictionaries",
        "Merge numeric dictionaries",
        "easy",
        "data contains two dictionaries from string keys to integers. Return a dictionary containing the union of their keys and the sum of values for shared keys.",
        "dictionaries",
        COLLECTION_SKILLS,
        "first, second = data\nreturn {key: first.get(key, 0) + second.get(key, 0) for key in first.keys() | second.keys()}",
        (
            ([{"a": 2}, {"a": 3, "b": 1}], {"a": 5, "b": 1}),
            ([{"x": -4}, {"x": 4}], {"x": 0}),
            ([{}, {}], {}),
            ([{}, {"a": 2}], {"a": 2}),
            ([{"b": 1}, {"a": 2}], {"a": 2, "b": 1}),
        ),
    ),
    Exercise(
        "course-common-word",
        "Most common normalized word",
        "easy",
        "Split string data on whitespace and lowercase each word. Return the most frequent word, breaking ties lexicographically. Return an empty string if there are no words.",
        "dictionaries",
        COLLECTION_SKILLS,
        "from collections import Counter\ncounts = Counter(data.lower().split())\nreturn min(counts, key=lambda word: (-counts[word], word)) if counts else ''",
        (
            ("Cat dog CAT", "cat"),
            ("b a b a", "a"),
            ("", ""),
            ("  word ", "word"),
            ("x! x x!", "x!"),
        ),
    ),
    Exercise(
        "course-repeated-word-indices",
        "Positions of repeated words",
        "medium",
        "Given a list of strings, return a dictionary containing only strings that occur more than once. Each value is the ascending list of that string's zero-based positions.",
        "dictionaries",
        COLLECTION_SKILLS,
        """
        positions = {}
        for index, word in enumerate(data):
            positions.setdefault(word, []).append(index)
        return {word: indices for word, indices in positions.items() if len(indices) > 1}
        """,
        (
            (["a", "b", "a", "c", "b"], {"a": [0, 2], "b": [1, 4]}),
            (["x"], {}),
            ([], {}),
            (["", ""], {"": [0, 1]}),
            (["A", "a", "A"], {"A": [0, 2]}),
        ),
    ),
    Exercise(
        "course-zip-dictionary",
        "Build a dictionary from pairs of lists",
        "easy",
        "data is [keys, values], a list of string keys and a list of integer values. Pair corresponding items up to the shorter list. A later duplicate key replaces its earlier value.",
        "dictionaries",
        COLLECTION_SKILLS,
        "keys, values = data\nreturn dict(zip(keys, values))",
        (
            ([["a", "b"], [3, 4]], {"a": 3, "b": 4}),
            ([["a", "a"], [1, 2]], {"a": 2}),
            ([[], [2]], {}),
            ([["a", "b"], [5]], {"a": 5}),
            ([[""], [0]], {"": 0}),
        ),
    ),
    Exercise(
        "course-required-fields",
        "Find missing record fields",
        "easy",
        "data is [record, required], a dictionary and a list of required string keys. Return missing distinct keys sorted lexicographically. A key whose value is None is still present.",
        "dictionaries",
        COLLECTION_SKILLS,
        "record, required = data\nreturn sorted(set(required) - record.keys())",
        (
            ([{"name": "Ada"}, ["name", "age"]], ["age"]),
            ([{"x": None}, ["x"]], []),
            ([{}, []], []),
            ([{}, ["z", "a", "z"]], ["a", "z"]),
            ([{"b": 0}, ["a", "b"]], ["a"]),
        ),
    ),
    Exercise(
        "course-rank-score-records",
        "Rank scored records",
        "medium",
        "data is a list of [name, score] records. Return records sorted by descending integer score and then ascending name. Preserve identical records.",
        "lists",
        ("Algorithms", "Data Structures", "Code Quality"),
        "return sorted(data, key=lambda record: (-record[1], record[0]))",
        (
            ([["b", 8], ["a", 8], ["c", 9]], [["c", 9], ["a", 8], ["b", 8]]),
            ([["x", -5], ["y", 0]], [["y", 0], ["x", -5]]),
            ([], []),
            ([["a", 1]], [["a", 1]]),
            ([["b", 2], ["b", 2]], [["b", 2], ["b", 2]]),
        ),
    ),
    Exercise(
        "course-absolute-sort",
        "Sort by absolute magnitude",
        "easy",
        "Sort integer list data by ascending absolute value, then by ascending numeric value when magnitudes tie. Preserve duplicates.",
        "lists",
        COLLECTION_SKILLS,
        "return sorted(data, key=lambda value: (abs(value), value))",
        (
            ([3, -1, 1, -3, 0], [0, -1, 1, -3, 3]),
            ([4, -4], [-4, 4]),
            ([], []),
            ([-7], [-7]),
            ([2, 2, -1], [-1, 2, 2]),
        ),
    ),
    Exercise(
        "course-sort-distinct-by-frequency",
        "Sort distinct integers by frequency",
        "medium",
        "Return the distinct integers in list data, ordered by decreasing frequency and then increasing value.",
        "dictionaries",
        EFFICIENCY_SKILLS,
        "from collections import Counter\ncounts = Counter(data)\nreturn sorted(counts, key=lambda value: (-counts[value], value))",
        (
            ([3, 1, 3, 2, 2, 3], [3, 2, 1]),
            ([7, 2, 7, 2], [2, 7]),
            ([], []),
            ([9], [9]),
            ([-1, 0, -1, 0, 0], [0, -1]),
        ),
    ),
    Exercise(
        "course-pair-sum-count",
        "Count pairs with a target sum",
        "medium",
        "data is [nums, target]. Count index pairs i < j whose integer values sum to target. Repeated values at different indices count separately.",
        "dictionaries",
        EFFICIENCY_SKILLS,
        """
        counts = {}
        result = 0
        nums, target = data
        for value in nums:
            result += counts.get(target - value, 0)
            counts[value] = counts.get(value, 0) + 1
        return result
        """,
        (
            ([[1, 2, 3, 2], 4], 2),
            ([[2, 2, 2], 4], 3),
            ([[], 0], 0),
            ([[0, 0, 0], 0], 3),
            ([[-2, -1, 1, 2], 0], 2),
        ),
    ),
    Exercise(
        "course-pair-difference-count",
        "Count pairs with a given gap",
        "medium",
        "data is [nums, gap] with nonnegative gap. Count index pairs i < j whose absolute numeric difference equals gap.",
        "dictionaries",
        EFFICIENCY_SKILLS,
        """
        nums, gap = data
        counts = {}
        result = 0
        for value in nums:
            result += counts.get(value - gap, 0)
            if gap:
                result += counts.get(value + gap, 0)
            counts[value] = counts.get(value, 0) + 1
        return result
        """,
        (
            ([[1, 3, 2, 5], 2], 2),
            ([[1, 1, 1], 0], 3),
            ([[], 1], 0),
            ([[-3, 0, 3], 3], 2),
            ([[2, 4, 2, 4], 2], 4),
        ),
    ),
    Exercise(
        "course-exclude-values",
        "Exclude values from a list",
        "easy",
        "data contains two integer lists. Return the items of the first list that never appear in the second, preserving order and repetitions.",
        "dictionaries",
        COLLECTION_SKILLS,
        "first, second = data\nexcluded = set(second)\nreturn [value for value in first if value not in excluded]",
        (
            ([[1, 2, 1, 3], [2]], [1, 1, 3]),
            ([[5, 5], [5]], []),
            ([[], [1]], []),
            ([[7, 6], []], [7, 6]),
            ([[-1, 0, -1], [-1]], [0]),
        ),
    ),
    Exercise(
        "course-words-by-length",
        "Group words by length",
        "medium",
        "Group the input list of strings by length. Return groups as lists of strings, ordered by increasing length, with each group sorted lexicographically. Retain repeated words.",
        "dictionaries",
        COLLECTION_SKILLS,
        "groups = {}\nfor word in data:\n    groups.setdefault(len(word), []).append(word)\nreturn [sorted(groups[length]) for length in sorted(groups)]",
        (
            (["bb", "a", "cc", "b"], [["a", "b"], ["bb", "cc"]]),
            (["", "x", ""], [["", ""], ["x"]]),
            ([], []),
            (["one"], [["one"]]),
            (["z", "a", "z"], [["a", "z", "z"]]),
        ),
    ),
    Exercise(
        "course-matrix-transpose",
        "Transpose a rectangular matrix",
        "easy",
        "data is a rectangular integer matrix. Return its transpose, exchanging rows and columns. An empty matrix produces [].",
        "lists",
        COLLECTION_SKILLS,
        "return [list(column) for column in zip(*data)]",
        (
            ([[1, 2, 3], [4, 5, 6]], [[1, 4], [2, 5], [3, 6]]),
            ([[7]], [[7]]),
            ([], []),
            ([[1, 2]], [[1], [2]]),
            ([[1], [2]], [[1, 2]]),
        ),
    ),
    Exercise(
        "course-main-diagonal",
        "Extract the main diagonal",
        "easy",
        "data is a rectangular integer matrix. Return data[i][i] for valid row and column indices i, in order. An empty matrix produces [].",
        "lists",
        COLLECTION_SKILLS,
        "return [data[index][index] for index in range(min(len(data), len(data[0]) if data else 0))]",
        (
            ([[1, 2], [3, 4]], [1, 4]),
            ([[1, 2, 3]], [1]),
            ([], []),
            ([[1], [2]], [1]),
            ([[0, -1], [2, 3], [4, 5]], [0, 3]),
        ),
    ),
    Exercise(
        "course-matrix-row-column-totals",
        "Row and column totals",
        "easy",
        "data is a rectangular integer matrix. Return [row_sums, column_sums], retaining original order. An empty matrix returns [[], []].",
        "lists",
        COLLECTION_SKILLS,
        "return [[sum(row) for row in data], [sum(column) for column in zip(*data)]]",
        (
            ([[1, 2], [3, 4]], [[3, 7], [4, 6]]),
            ([[1, 2, 3]], [[6], [1, 2, 3]]),
            ([], [[], []]),
            ([[4], [-4]], [[4, -4], [0]]),
            ([[0, 0]], [[0], [0, 0]]),
        ),
    ),
    Exercise(
        "course-matrix-product",
        "Multiply two matrices",
        "medium",
        "data is [A, B], two nonempty rectangular integer matrices with compatible dimensions (columns of A equal rows of B). Return their matrix product.",
        "lists",
        EFFICIENCY_SKILLS,
        "a, b = data\ncolumns = list(zip(*b))\nreturn [[sum(x * y for x, y in zip(row, column)) for column in columns] for row in a]",
        (
            ([[[1, 2], [3, 4]], [[5, 6], [7, 8]]], [[19, 22], [43, 50]]),
            ([[[2, 3]], [[4], [5]]], [[23]]),
            ([[[0]], [[9]]], [[0]]),
            ([[[-2, 1]], [[3], [4]]], [[-2]]),
            ([[[1], [2]], [[3, 4]]], [[3, 4], [6, 8]]),
        ),
    ),
    Exercise(
        "course-rotate-rectangular-left",
        "Rotate a rectangular matrix left",
        "medium",
        "Rotate rectangular integer matrix data 90 degrees counterclockwise and return the resulting matrix. Empty input returns [].",
        "lists",
        COLLECTION_SKILLS,
        "return [list(column) for column in zip(*data)][::-1]",
        (
            ([[1, 2, 3], [4, 5, 6]], [[3, 6], [2, 5], [1, 4]]),
            ([[7]], [[7]]),
            ([], []),
            ([[1, 2]], [[2], [1]]),
            ([[1], [2]], [[1, 2]]),
        ),
    ),
    Exercise(
        "course-matrix-border-sum",
        "Sum a matrix boundary",
        "easy",
        "Return the sum of all boundary cells in a rectangular integer matrix, counting each cell once even if the matrix has one row or column.",
        "lists",
        COLLECTION_SKILLS,
        """
        if not data or not data[0]:
            return 0
        rows, columns = len(data), len(data[0])
        return sum(
            data[i][j]
            for i in range(rows)
            for j in range(columns)
            if i in (0, rows - 1) or j in (0, columns - 1)
        )
        """,
        (
            ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], 40),
            ([[1, 2]], 3),
            ([], 0),
            ([[5]], 5),
            ([[1], [-2], [4]], 3),
        ),
    ),
    Exercise(
        "course-zero-counts-by-row",
        "Count zero cells by row",
        "easy",
        "For each row of integer matrix data, count cells equal to zero. Return a list of counts in row order. Empty rows are allowed.",
        "lists",
        COLLECTION_SKILLS,
        "return [row.count(0) for row in data]",
        (
            ([[0, 1, 0], [2, 3, 4]], [2, 0]),
            ([[0], [0]], [1, 1]),
            ([], []),
            ([[], []], [0, 0]),
            ([[-1, 0]], [1]),
        ),
    ),
    Exercise(
        "course-sorted-matrix-rows",
        "Check that each row is sorted",
        "easy",
        "Return whether every row of integer matrix data is nondecreasing from left to right. Empty rows and an empty matrix meet the condition.",
        "lists",
        COLLECTION_SKILLS,
        "return all(all(a <= b for a, b in zip(row, row[1:])) for row in data)",
        (
            ([[1, 2], [0, 0]], True),
            ([[1, 3, 2]], False),
            ([], True),
            ([[], [1]], True),
            ([[-3, -2], [4, 1]], False),
        ),
    ),
    Exercise(
        "course-checkerboard",
        "Construct a checkerboard matrix",
        "easy",
        "data is [rows, columns], both nonnegative. Return a matrix of alternating 0 and 1, starting with 0 at position [0][0] and alternating horizontally and vertically.",
        "lists",
        COLLECTION_SKILLS,
        "rows, columns = data\nreturn [[(i + j) % 2 for j in range(columns)] for i in range(rows)]",
        (
            ([2, 3], [[0, 1, 0], [1, 0, 1]]),
            ([1, 4], [[0, 1, 0, 1]]),
            ([0, 3], []),
            ([2, 0], [[], []]),
            ([1, 1], [[0]]),
        ),
    ),
    Exercise(
        "course-grid-local-minima",
        "Find strict local minima in a grid",
        "medium",
        "data is a rectangular integer matrix. Return [row, column] coordinates in row-major order for cells strictly smaller than every existing horizontal and vertical neighbor. A cell with no neighbors qualifies.",
        "algorithms",
        EFFICIENCY_SKILLS,
        """
        if not data or not data[0]:
            return []
        rows, columns = len(data), len(data[0])
        result = []
        for i in range(rows):
            for j in range(columns):
                neighbors = ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
                if all(data[i][j] < data[r][c] for r, c in neighbors if 0 <= r < rows and 0 <= c < columns):
                    result.append([i, j])
        return result
        """,
        (
            ([[1, 4], [3, 2]], [[0, 0], [1, 1]]),
            ([[5]], [[0, 0]]),
            ([], []),
            ([[2, 2]], []),
            ([[3, 1, 4], [2, 5, 0]], [[0, 1], [1, 0], [1, 2]]),
        ),
    ),
)
