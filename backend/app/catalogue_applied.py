"""Stateful programming, data parsing and graph problems."""

from .catalogue_types import Exercise

STATE_SKILLS = ("Data Structures", "Algorithms", "Code Quality")
PARSING_SKILLS = ("Code Quality", "Algorithms", "Edge Cases")
GRAPH_SKILLS = ("Algorithms", "Data Structures", "Time Complexity")

EXERCISES = (
    Exercise(
        "course-bank-transactions",
        "Process bank account transactions",
        "medium",
        "data is [initial_balance, transactions], with nonnegative integer amounts and transactions [operation, amount]. A deposit increases the balance; a withdraw succeeds only if sufficient funds remain. Return [final_balance, rejected_withdrawals].",
        "classes",
        STATE_SKILLS,
        """
        balance, transactions = data
        rejected = 0
        for operation, amount in transactions:
            if operation == 'deposit':
                balance += amount
            elif amount <= balance:
                balance -= amount
            else:
                rejected += 1
        return [balance, rejected]
        """,
        (
            ([10, [["deposit", 5], ["withdraw", 8], ["withdraw", 9]]], [7, 1]),
            ([0, [["withdraw", 1]]], [0, 1]),
            ([3, []], [3, 0]),
            ([5, [["withdraw", 5]]], [0, 0]),
            ([0, [["deposit", 4], ["withdraw", 0]]], [4, 0]),
        ),
    ),
    Exercise(
        "course-shopping-cart",
        "Maintain a shopping cart",
        "medium",
        "data is a list of [operation, item, quantity] commands, with positive integer quantities. Add increases an item's quantity; remove decreases it, clamping at zero. Return a dictionary of items with positive final quantities.",
        "classes",
        STATE_SKILLS,
        """
        cart = {}
        for operation, item, quantity in data:
            if operation == 'add':
                cart[item] = cart.get(item, 0) + quantity
            else:
                remaining = cart.get(item, 0) - quantity
                if remaining > 0:
                    cart[item] = remaining
                else:
                    cart.pop(item, None)
        return cart
        """,
        (
            ([["add", "a", 5], ["add", "b", 1], ["remove", "a", 2]], {"a": 3, "b": 1}),
            ([["remove", "a", 2]], {}),
            ([], {}),
            ([["add", "x", 2], ["remove", "x", 3]], {}),
            ([["add", "a", 2], ["add", "a", 3]], {"a": 5}),
        ),
    ),
    Exercise(
        "course-library-loans",
        "Track borrowed books",
        "medium",
        "data is a list of [operation, book] commands. Each book can be borrowed only while available, and returned only while borrowed. Ignore invalid commands, and return [sorted list of books still borrowed, invalid command count].",
        "classes",
        STATE_SKILLS,
        """
        borrowed = set()
        invalid = 0
        for operation, book in data:
            if operation == 'borrow':
                if book in borrowed:
                    invalid += 1
                else:
                    borrowed.add(book)
            elif book in borrowed:
                borrowed.remove(book)
            else:
                invalid += 1
        return [sorted(borrowed), invalid]
        """,
        (
            ([["borrow", "b"], ["borrow", "a"], ["return", "b"]], [["a"], 0]),
            ([["return", "a"]], [[], 1]),
            ([], [[], 0]),
            ([["borrow", "x"], ["borrow", "x"]], [["x"], 1]),
            ([["borrow", "x"], ["return", "x"]], [[], 0]),
        ),
    ),
    Exercise(
        "course-lru-cache-simulation",
        "Simulate a least-recently-used cache",
        "hard",
        "data is [capacity, commands], with nonnegative capacity. Commands are ['put', key, value] or ['get', key]. A get returns the stored value or -1 when missing. Accessed or updated keys become most recent; evict the least recently used key when over capacity. Return results of get commands in order.",
        "classes",
        GRAPH_SKILLS,
        """
        from collections import OrderedDict
        capacity, commands = data
        cache = OrderedDict()
        results = []
        for command in commands:
            operation, key = command[:2]
            if operation == 'get':
                if key in cache:
                    cache.move_to_end(key)
                results.append(cache.get(key, -1))
            else:
                cache[key] = command[2]
                cache.move_to_end(key)
                if len(cache) > capacity:
                    cache.popitem(last=False)
        return results
        """,
        (
            (
                [
                    2,
                    [
                        ["put", "a", 1],
                        ["put", "b", 2],
                        ["get", "a"],
                        ["put", "c", 3],
                        ["get", "b"],
                        ["get", "c"],
                    ],
                ],
                [1, -1, 3],
            ),
            ([0, [["put", "x", 5], ["get", "x"]]], [-1]),
            ([2, []], []),
            ([1, [["put", "a", 2], ["put", "a", 9], ["get", "a"]]], [9]),
            ([1, [["get", "z"], ["put", "a", 3], ["get", "a"]]], [-1, 3]),
        ),
    ),
    Exercise(
        "course-fifo-command-queue",
        "Simulate a FIFO queue",
        "medium",
        "data contains commands ['push', integer], ['pop'] or ['peek']. Push appends to the back, pop removes and returns the front, peek returns the front without removing it. Pop and peek on an empty queue return None. Return results of pop and peek commands.",
        "classes",
        STATE_SKILLS,
        """
        from collections import deque
        queue = deque()
        results = []
        for command in data:
            if command[0] == 'push':
                queue.append(command[1])
            elif command[0] == 'pop':
                results.append(queue.popleft() if queue else None)
            else:
                results.append(queue[0] if queue else None)
        return results
        """,
        (
            ([["push", 1], ["push", 2], ["peek"], ["pop"], ["pop"]], [1, 1, 2]),
            ([["pop"], ["peek"]], [None, None]),
            ([], []),
            ([["push", 0]], []),
            ([["push", -1], ["pop"], ["pop"]], [-1, None]),
        ),
    ),
    Exercise(
        "course-minimum-stack",
        "Simulate a stack with minimum queries",
        "medium",
        "data contains ['push', integer], ['pop'], and ['min'] commands. Pop removes and returns the most recently pushed item; min returns the smallest current item without removing it. Return results of pop and min, with None for queries on an empty stack. Aim for constant time per command.",
        "classes",
        GRAPH_SKILLS,
        """
        stack = []
        results = []
        for command in data:
            operation = command[0]
            if operation == 'push':
                value = command[1]
                stack.append((value, min(value, stack[-1][1]) if stack else value))
            elif operation == 'pop':
                results.append(stack.pop()[0] if stack else None)
            else:
                results.append(stack[-1][1] if stack else None)
        return results
        """,
        (
            ([["push", 3], ["push", 1], ["min"], ["pop"], ["min"]], [1, 1, 3]),
            ([["min"], ["pop"]], [None, None]),
            ([], []),
            ([["push", 2], ["push", 2], ["pop"], ["min"]], [2, 2]),
            ([["push", -4], ["min"]], [-4]),
        ),
    ),
    Exercise(
        "course-browser-history",
        "Simulate browser history",
        "medium",
        "data is [homepage, commands]. Commands ['visit', page] clear forward history; ['back', steps] and ['forward', steps] move up to the available number of steps. Return the current page after every command.",
        "classes",
        STATE_SKILLS,
        """
        homepage, commands = data
        pages = [homepage]
        index = 0
        results = []
        for operation, argument in commands:
            if operation == 'visit':
                pages = pages[:index + 1] + [argument]
                index += 1
            elif operation == 'back':
                index = max(0, index - argument)
            else:
                index = min(len(pages) - 1, index + argument)
            results.append(pages[index])
        return results
        """,
        (
            (
                ["home", [["visit", "a"], ["visit", "b"], ["back", 1], ["forward", 1]]],
                ["a", "b", "a", "b"],
            ),
            (["x", [["back", 9], ["forward", 9]]], ["x", "x"]),
            (["home", []], []),
            (
                ["h", [["visit", "a"], ["back", 1], ["visit", "b"], ["forward", 1]]],
                ["a", "h", "b", "b"],
            ),
            (["a", [["visit", "a"], ["back", 1]]], ["a", "a"]),
        ),
    ),
    Exercise(
        "course-task-cooldown",
        "Schedule tasks with a cooldown",
        "hard",
        "data is [tasks, cooldown], where tasks are string labels and cooldown is nonnegative. Each unit of time executes one task or is idle; two tasks with the same label require at least cooldown intervening units. Reorder tasks freely and return minimum total units.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from collections import Counter
        tasks, cooldown = data
        if not tasks:
            return 0
        counts = Counter(tasks)
        highest = max(counts.values())
        tied = sum(count == highest for count in counts.values())
        return max(len(tasks), (highest - 1) * (cooldown + 1) + tied)
        """,
        (
            ([["A", "A", "A", "B", "B", "B"], 2], 8),
            ([["A", "B", "A"], 0], 3),
            ([[], 4], 0),
            ([["X", "X"], 3], 5),
            ([["A", "B", "C"], 8], 3),
        ),
    ),
    Exercise(
        "course-job-wait-times",
        "Calculate first-come-first-served waits",
        "medium",
        "data contains jobs [arrival_time, duration], with nonnegative integer times and arrival times in nondecreasing order. One worker starts each job when available, preserving input order for ties. Return each job's wait before it starts.",
        "algorithms",
        STATE_SKILLS,
        """
        available = 0
        waits = []
        for arrival, duration in data:
            start = max(available, arrival)
            waits.append(start - arrival)
            available = start + duration
        return waits
        """,
        (
            ([[0, 4], [1, 2], [8, 1]], [0, 3, 0]),
            ([[2, 2], [2, 3]], [0, 2]),
            ([], []),
            ([[0, 0], [0, 2]], [0, 0]),
            ([[0, 5], [3, 2], [4, 1]], [0, 2, 3]),
        ),
    ),
    Exercise(
        "course-merge-sorted-streams",
        "Merge multiple sorted lists",
        "hard",
        "data is a list of integer lists, each sorted nondecreasing. Return a single sorted list preserving duplicates, using O(total_items log(number_of_lists)) time.",
        "algorithms",
        GRAPH_SKILLS,
        "from heapq import merge\nreturn list(merge(*data))",
        (
            ([[1, 4, 5], [1, 3, 4], [2, 6]], [1, 1, 2, 3, 4, 4, 5, 6]),
            ([[], [1], []], [1]),
            ([], []),
            ([[-3, -1], [-2, 0]], [-3, -2, -1, 0]),
            ([[5, 5]], [5, 5]),
        ),
    ),
    Exercise(
        "course-top-frequent-words",
        "Find k most frequent words",
        "medium",
        "data is [words, k], with case-sensitive strings and nonnegative k. Return up to k distinct words by decreasing frequency, breaking ties by ascending lexicographic order.",
        "dictionaries",
        GRAPH_SKILLS,
        "from collections import Counter\nwords, k = data\ncounts = Counter(words)\nreturn sorted(counts, key=lambda word: (-counts[word], word))[:k]",
        (
            ([["apple", "pear", "apple", "pear", "plum"], 2], ["apple", "pear"]),
            ([["b", "a"], 1], ["a"]),
            ([[], 4], []),
            ([["x"], 0], []),
            ([["a", "b", "b"], 9], ["b", "a"]),
        ),
    ),
    Exercise(
        "course-running-doubled-median",
        "Running doubled median",
        "hard",
        "Return twice the median of each nonempty prefix of integer list data, as an integer. The even-length median is the mean of the middle two values. Aim for O(n log n) total time.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from heapq import heappop, heappush
        lower = []
        upper = []
        result = []
        for value in data:
            heappush(lower, -value)
            heappush(upper, -heappop(lower))
            if len(upper) > len(lower):
                heappush(lower, -heappop(upper))
            if len(lower) == len(upper):
                result.append(-lower[0] + upper[0])
            else:
                result.append(-2 * lower[0])
        return result
        """,
        (
            ([1, 5, 2, 10], [2, 6, 4, 7]),
            ([3, 3, 3], [6, 6, 6]),
            ([], []),
            ([-5], [-10]),
            ([-2, 0, -4], [-4, -2, -4]),
        ),
    ),
    Exercise(
        "course-parse-quoted-record",
        "Parse a comma-separated record",
        "hard",
        "Parse a valid single-line comma-separated string into a list of fields. Fields may be enclosed in double quotes; commas inside quotes are literal, and two consecutive double quotes inside a quoted field mean one literal quote. Preserve whitespace and empty fields.",
        "strings",
        PARSING_SKILLS,
        """
        fields = []
        field = []
        quoted = False
        index = 0
        while index < len(data):
            char = data[index]
            if char == '"':
                if quoted and index + 1 < len(data) and data[index + 1] == '"':
                    field.append('"')
                    index += 1
                else:
                    quoted = not quoted
            elif char == ',' and not quoted:
                fields.append(''.join(field))
                field = []
            else:
                field.append(char)
            index += 1
        fields.append(''.join(field))
        return fields
        """,
        (
            ('a,"b,c",d', ["a", "b,c", "d"]),
            ('"a""b",c', ['a"b', "c"]),
            ("", [""]),
            ("a,,", ["a", "", ""]),
            ('"", x', ["", " x"]),
        ),
    ),
    Exercise(
        "course-parse-query-values",
        "Parse repeated query parameters",
        "medium",
        "data is a query string without a leading question mark. Split nonempty input at '&' into key=value pairs, splitting each pair only at its first '='. Keys are nonempty and no percent decoding is needed. Return a dictionary mapping keys to lists of values in original order.",
        "strings",
        PARSING_SKILLS,
        """
        values = {}
        if not data:
            return values
        for pair in data.split('&'):
            key, value = pair.split('=', 1)
            values.setdefault(key, []).append(value)
        return values
        """,
        (
            ("a=1&b=2&a=3", {"a": ["1", "3"], "b": ["2"]}),
            ("x=a=b", {"x": ["a=b"]}),
            ("", {}),
            ("a=", {"a": [""]}),
            ("A=1&a=2", {"A": ["1"], "a": ["2"]}),
        ),
    ),
    Exercise(
        "course-validate-ipv4",
        "Validate an IPv4 address",
        "medium",
        "Return whether string data is a dotted IPv4 address: exactly four decimal ASCII integer groups from 0 through 255, with no leading zeros except the single digit 0. No surrounding whitespace is allowed.",
        "strings",
        PARSING_SKILLS,
        "parts = data.split('.')\nreturn len(parts) == 4 and all(part.isascii() and part.isdigit() and (len(part) == 1 or part[0] != '0') and len(part) <= 3 and int(part) <= 255 for part in parts)",
        (
            ("192.168.0.1", True),
            ("256.1.1.1", False),
            ("", False),
            ("1.01.2.3", False),
            ("0.0.0.0", True),
        ),
    ),
    Exercise(
        "course-password-rules",
        "Check basic password rules",
        "easy",
        "Return whether string data has length at least 8, contains at least one ASCII uppercase letter, lowercase letter, decimal digit and one symbol from !@#$%^&*, and contains no whitespace.",
        "conditions",
        PARSING_SKILLS,
        """
        return (
            len(data) >= 8
            and any('A' <= char <= 'Z' for char in data)
            and any('a' <= char <= 'z' for char in data)
            and any('0' <= char <= '9' for char in data)
            and any(char in '!@#$%^&*' for char in data)
            and not any(char.isspace() for char in data)
        )
        """,
        (
            ("Abcd12!x", True),
            ("abcd12!x", False),
            ("", False),
            ("Ab1!", False),
            ("Abcd 12!", False),
        ),
    ),
    Exercise(
        "course-compare-versions",
        "Compare dotted numeric versions",
        "medium",
        "data is [first, second], two nonempty version strings containing dot-separated nonnegative decimal integers. Ignore leading zeros in each component, and treat missing trailing components as zero. Return -1, 0 or 1 according to ordering.",
        "strings",
        PARSING_SKILLS,
        """
        from itertools import zip_longest
        first, second = data
        for a, b in zip_longest(map(int, first.split('.')), map(int, second.split('.')), fillvalue=0):
            if a != b:
                return 1 if a > b else -1
        return 0
        """,
        (
            (["1.01", "1.1"], 0),
            (["1.0.1", "1"], 1),
            (["0.9", "1.0"], -1),
            (["2.0", "2"], 0),
            (["1.10", "1.2"], 1),
        ),
    ),
    Exercise(
        "course-total-active-time",
        "Calculate total active time",
        "medium",
        "data is a list of half-open intervals [start, end) with start <= end. Return total length covered by their union, counting overlapping time once.",
        "algorithms",
        GRAPH_SKILLS,
        """
        if not data:
            return 0
        intervals = sorted(data)
        start, end = intervals[0]
        total = 0
        for next_start, next_end in intervals[1:]:
            if next_start <= end:
                end = max(end, next_end)
            else:
                total += end - start
                start, end = next_start, next_end
        return total + end - start
        """,
        (
            ([[0, 5], [3, 8], [10, 12]], 10),
            ([[1, 2], [2, 4]], 3),
            ([], 0),
            ([[7, 7]], 0),
            ([[-5, 0], [-3, -1]], 5),
        ),
    ),
    Exercise(
        "course-time-elapsed",
        "Compute minutes across midnight",
        "easy",
        "data is [start, end] in valid 24-hour HH:MM format. Return elapsed minutes, assuming end is on the next day when it is earlier than start. Equal times mean zero elapsed minutes.",
        "strings",
        PARSING_SKILLS,
        "start, end = data\na, b = map(int, start.split(':'))\nc, d = map(int, end.split(':'))\nreturn (c * 60 + d - a * 60 - b) % (24 * 60)",
        (
            (["09:15", "11:00"], 105),
            (["23:50", "00:10"], 20),
            (["00:00", "00:00"], 0),
            (["12:00", "12:01"], 1),
            (["00:00", "23:59"], 1439),
        ),
    ),
    Exercise(
        "course-normalize-absolute-path",
        "Simplify an absolute path",
        "medium",
        "Normalize a Unix-style absolute path string. Ignore repeated slashes and '.' components; '..' removes the previous component if one exists. Return a single leading slash and no trailing slash except for root. Treat other names literally.",
        "strings",
        PARSING_SKILLS,
        """
        parts = []
        for part in data.split('/'):
            if part in ('', '.'):
                continue
            if part == '..':
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        return '/' + '/'.join(parts)
        """,
        (
            ("/a//b/./c/../", "/a/b"),
            ("/../", "/"),
            ("/", "/"),
            ("/home/../x", "/x"),
            ("/a/.../b", "/a/.../b"),
        ),
    ),
    Exercise(
        "course-directed-reachability",
        "Reachability in a directed graph",
        "medium",
        "data is [n, edges, start, end], with vertices 0 through n-1, valid directed edge pairs [u, v], and valid endpoints. Return whether a directed path exists from start to end; a zero-edge path is allowed.",
        "algorithms",
        GRAPH_SKILLS,
        """
        n, edges, start, end = data
        graph = [[] for _ in range(n)]
        for a, b in edges:
            graph[a].append(b)
        stack = [start]
        seen = {start}
        while stack:
            node = stack.pop()
            if node == end:
                return True
            for neighbor in graph[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        return False
        """,
        (
            ([4, [[0, 1], [1, 3]], 0, 3], True),
            ([3, [[0, 1], [1, 2]], 2, 0], False),
            ([1, [], 0, 0], True),
            ([2, [], 0, 1], False),
            ([3, [[0, 1], [1, 0]], 0, 2], False),
        ),
    ),
    Exercise(
        "course-unweighted-shortest-path",
        "Shortest path in an undirected graph",
        "medium",
        "data is [n, edges, start, end], with n vertices numbered 0 through n-1, undirected edge pairs and valid endpoints. Return the minimum number of edges from start to end, or -1 if unreachable.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from collections import deque
        n, edges, start, end = data
        graph = [[] for _ in range(n)]
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        queue = deque([(start, 0)])
        seen = {start}
        while queue:
            node, distance = queue.popleft()
            if node == end:
                return distance
            for neighbor in graph[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append((neighbor, distance + 1))
        return -1
        """,
        (
            ([4, [[0, 1], [1, 2], [0, 3], [3, 2]], 0, 2], 2),
            ([3, [[0, 1]], 0, 2], -1),
            ([1, [], 0, 0], 0),
            ([2, [[0, 1]], 1, 0], 1),
            ([3, [[0, 1], [1, 2], [0, 2]], 0, 2], 1),
        ),
    ),
    Exercise(
        "course-graph-component-count",
        "Count graph connected components",
        "medium",
        "data is [n, edges], with n vertices numbered 0 through n-1 and undirected edge pairs. Return the number of connected components, counting isolated vertices. A graph with zero vertices has zero components.",
        "algorithms",
        GRAPH_SKILLS,
        """
        n, edges = data
        graph = [[] for _ in range(n)]
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        seen = set()
        components = 0
        for node in range(n):
            if node in seen:
                continue
            components += 1
            stack = [node]
            seen.add(node)
            while stack:
                for neighbor in graph[stack.pop()]:
                    if neighbor not in seen:
                        seen.add(neighbor)
                        stack.append(neighbor)
        return components
        """,
        (
            ([5, [[0, 1], [1, 2], [3, 4]]], 2),
            ([3, []], 3),
            ([0, []], 0),
            ([1, [[0, 0]]], 1),
            ([4, [[0, 1], [1, 2], [2, 3]]], 1),
        ),
    ),
    Exercise(
        "course-undirected-cycle",
        "Detect an undirected graph cycle",
        "hard",
        "data is [n, edges], with vertices numbered 0 through n-1 and undirected edge pairs. No two edges connect the same unordered pair. Return whether the graph has a cycle, counting a self-loop as a cycle.",
        "algorithms",
        GRAPH_SKILLS,
        """
        n, edges = data
        parent = list(range(n))
        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node
        for a, b in edges:
            first, second = find(a), find(b)
            if first == second:
                return True
            parent[second] = first
        return False
        """,
        (
            ([3, [[0, 1], [1, 2], [2, 0]]], True),
            ([4, [[0, 1], [1, 2]]], False),
            ([0, []], False),
            ([1, [[0, 0]]], True),
            ([4, [[0, 1], [2, 3]]], False),
        ),
    ),
    Exercise(
        "course-directed-cycle",
        "Detect a directed graph cycle",
        "hard",
        "data is [n, edges] for a directed graph on vertices 0 through n-1. Return True if a directed cycle exists, including a self-loop, otherwise False.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from collections import deque
        n, edges = data
        graph = [[] for _ in range(n)]
        indegree = [0] * n
        for a, b in edges:
            graph[a].append(b)
            indegree[b] += 1
        queue = deque(index for index, degree in enumerate(indegree) if degree == 0)
        visited = 0
        while queue:
            node = queue.popleft()
            visited += 1
            for neighbor in graph[node]:
                indegree[neighbor] -= 1
                if indegree[neighbor] == 0:
                    queue.append(neighbor)
        return visited != n
        """,
        (
            ([3, [[0, 1], [1, 2], [2, 0]]], True),
            ([3, [[0, 1], [0, 2], [1, 2]]], False),
            ([0, []], False),
            ([1, [[0, 0]]], True),
            ([4, [[0, 1], [2, 3], [3, 2]]], True),
        ),
    ),
    Exercise(
        "course-topological-order",
        "Lexicographically smallest dependency order",
        "hard",
        "data is [n, edges], with tasks 0 through n-1 and dependency pairs [a, b] meaning a must precede b. Return the lexicographically smallest valid full ordering, or [] if no ordering exists.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from heapq import heapify, heappop, heappush
        n, edges = data
        graph = [[] for _ in range(n)]
        indegree = [0] * n
        for a, b in edges:
            graph[a].append(b)
            indegree[b] += 1
        ready = [node for node in range(n) if indegree[node] == 0]
        heapify(ready)
        result = []
        while ready:
            node = heappop(ready)
            result.append(node)
            for neighbor in graph[node]:
                indegree[neighbor] -= 1
                if indegree[neighbor] == 0:
                    heappush(ready, neighbor)
        return result if len(result) == n else []
        """,
        (
            ([4, [[0, 2], [1, 2], [2, 3]]], [0, 1, 2, 3]),
            ([3, [[2, 0]]], [1, 2, 0]),
            ([0, []], []),
            ([2, [[0, 1], [1, 0]]], []),
            ([3, []], [0, 1, 2]),
        ),
    ),
    Exercise(
        "course-weighted-shortest-path",
        "Shortest directed weighted path",
        "hard",
        "data is [n, edges, start, end], with directed edges [u, v, weight] and nonnegative integer weights. Return the minimum total weight of a path from start to end, or -1 when unreachable.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from heapq import heappop, heappush
        n, edges, start, end = data
        graph = [[] for _ in range(n)]
        for source, destination, weight in edges:
            graph[source].append((destination, weight))
        distances = [float('inf')] * n
        distances[start] = 0
        queue = [(0, start)]
        while queue:
            distance, node = heappop(queue)
            if distance != distances[node]:
                continue
            if node == end:
                return distance
            for neighbor, weight in graph[node]:
                candidate = distance + weight
                if candidate < distances[neighbor]:
                    distances[neighbor] = candidate
                    heappush(queue, (candidate, neighbor))
        return -1
        """,
        (
            ([4, [[0, 1, 1], [1, 3, 2], [0, 3, 8]], 0, 3], 3),
            ([3, [[0, 1, 2]], 0, 2], -1),
            ([1, [], 0, 0], 0),
            ([2, [[0, 1, 0]], 0, 1], 0),
            ([3, [[0, 1, 10], [0, 2, 1], [2, 1, 1]], 0, 1], 2),
        ),
    ),
    Exercise(
        "course-grid-shortest-path",
        "Shortest route through an obstacle grid",
        "hard",
        "data is [grid, start, end], with a nonempty rectangular grid of 0 (free) and 1 (blocked), and valid [row, column] coordinates. Move horizontally or vertically through free cells. Return minimum moves, or -1 if no route exists or an endpoint is blocked.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from collections import deque
        grid, start, end = data
        rows, columns = len(grid), len(grid[0])
        first, last = tuple(start), tuple(end)
        if grid[first[0]][first[1]] or grid[last[0]][last[1]]:
            return -1
        queue = deque([(first[0], first[1], 0)])
        seen = {first}
        while queue:
            row, col, distance = queue.popleft()
            if (row, col) == last:
                return distance
            for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
                if 0 <= r < rows and 0 <= c < columns and grid[r][c] == 0 and (r, c) not in seen:
                    seen.add((r, c))
                    queue.append((r, c, distance + 1))
        return -1
        """,
        (
            ([[[0, 1, 0], [0, 0, 0]], [0, 0], [0, 2]], 4),
            ([[[0, 1], [1, 0]], [0, 0], [1, 1]], -1),
            ([[[0]], [0, 0], [0, 0]], 0),
            ([[[1]], [0, 0], [0, 0]], -1),
            ([[[0, 0], [0, 0]], [0, 0], [1, 1]], 2),
        ),
    ),
    Exercise(
        "course-nearest-beacon-grid",
        "Distances to nearest beacons",
        "hard",
        "data is a rectangular grid containing 1 for a beacon and 0 for an empty cell. Return a matrix of Manhattan distances from each cell to its nearest beacon. If there are no beacons, use -1 for every cell.",
        "algorithms",
        GRAPH_SKILLS,
        """
        from collections import deque
        if not data:
            return []
        rows, columns = len(data), len(data[0])
        distances = [[-1] * columns for _ in range(rows)]
        queue = deque()
        for i in range(rows):
            for j in range(columns):
                if data[i][j] == 1:
                    distances[i][j] = 0
                    queue.append((i, j))
        while queue:
            row, col = queue.popleft()
            for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
                if 0 <= r < rows and 0 <= c < columns and distances[r][c] == -1:
                    distances[r][c] = distances[row][col] + 1
                    queue.append((r, c))
        return distances
        """,
        (
            ([[1, 0, 0], [0, 0, 1]], [[0, 1, 1], [1, 1, 0]]),
            ([[0, 0]], [[-1, -1]]),
            ([], []),
            ([[1]], [[0]]),
            ([[0], [0], [1]], [[2], [1], [0]]),
        ),
    ),
    Exercise(
        "course-land-perimeter",
        "Total land perimeter",
        "medium",
        "data is a rectangular grid of 0 (water) and 1 (land). Return the total number of orthogonal land-cell edges bordering water or the outside of the grid, including edges around enclosed water.",
        "algorithms",
        GRAPH_SKILLS,
        """
        rows = len(data)
        columns = len(data[0]) if data else 0
        perimeter = 0
        for i in range(rows):
            for j in range(columns):
                if data[i][j] == 0:
                    continue
                for r, c in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                    if not (0 <= r < rows and 0 <= c < columns) or data[r][c] == 0:
                        perimeter += 1
        return perimeter
        """,
        (
            ([[1, 1], [1, 0]], 8),
            ([[1]], 4),
            ([], 0),
            ([[0, 0]], 0),
            ([[1, 1, 1], [1, 0, 1], [1, 1, 1]], 16),
        ),
    ),
)
