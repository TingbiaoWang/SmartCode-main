"""Search, sliding-window, greedy and dynamic-programming exercises."""

from .catalogue_types import Exercise

ALGORITHM_SKILLS = ("Algorithms", "Time Complexity", "Edge Cases")
STRUCTURE_SKILLS = ("Algorithms", "Data Structures", "Time Complexity")

EXERCISES = (
    Exercise(
        "course-lower-bound",
        "Find a sorted insertion index",
        "medium",
        "data is [nums, target], with nums sorted nondecreasing. Return the first index where an element is at least target, or len(nums) if none. Aim for O(log n).",
        "algorithms",
        ALGORITHM_SKILLS,
        "from bisect import bisect_left\nnums, target = data\nreturn bisect_left(nums, target)",
        (
            ([[1, 3, 3, 5], 3], 1),
            ([[1, 2], 4], 2),
            ([[], 0], 0),
            ([[2, 2], 1], 0),
            ([[-3, 0, 6], 1], 2),
        ),
    ),
    Exercise(
        "course-upper-bound",
        "Find the first larger element",
        "medium",
        "data is [nums, target], with nums sorted nondecreasing. Return the first index containing a value strictly greater than target, or len(nums) when absent.",
        "algorithms",
        ALGORITHM_SKILLS,
        "from bisect import bisect_right\nnums, target = data\nreturn bisect_right(nums, target)",
        (
            ([[1, 3, 3, 5], 3], 3),
            ([[1, 2], 3], 2),
            ([[], 0], 0),
            ([[2, 2], 1], 0),
            ([[-3, 0, 6], 0], 2),
        ),
    ),
    Exercise(
        "course-sorted-target-range",
        "Locate a sorted target range",
        "medium",
        "data is [nums, target], with nums sorted nondecreasing. Return the first and last indices of target as [first, last], or [-1, -1] when absent. Aim for O(log n).",
        "algorithms",
        ALGORITHM_SKILLS,
        "from bisect import bisect_left, bisect_right\nnums, target = data\nleft = bisect_left(nums, target)\nreturn [left, bisect_right(nums, target) - 1] if left < len(nums) and nums[left] == target else [-1, -1]",
        (
            ([[1, 2, 2, 3], 2], [1, 2]),
            ([[1, 3], 2], [-1, -1]),
            ([[], 9], [-1, -1]),
            ([[5], 5], [0, 0]),
            ([[0, 0, 0], 0], [0, 2]),
        ),
    ),
    Exercise(
        "course-mountain-peak",
        "Locate a mountain peak",
        "medium",
        "data is a nonempty array strictly increasing up to its unique maximum and strictly decreasing after it; either side may be empty. Return the maximum's index using O(log n) time.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        left, right = 0, len(data) - 1
        while left < right:
            middle = (left + right) // 2
            if data[middle] < data[middle + 1]:
                left = middle + 1
            else:
                right = middle
        return left
        """,
        (
            ([1, 4, 7, 3, 2], 2),
            ([1, 2, 3], 2),
            ([5, 2, 1], 0),
            ([8], 0),
            ([-4, -1, -2], 1),
        ),
    ),
    Exercise(
        "course-integer-cube-root",
        "Floor integer cube root",
        "medium",
        "Given a nonnegative integer data, return the greatest integer r such that r cubed is at most data. Avoid floating-point rounding.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        left, right = 0, data
        while left < right:
            middle = (left + right + 1) // 2
            if middle ** 3 <= data:
                left = middle
            else:
                right = middle - 1
        return left
        """,
        ((27, 3), (63, 3), (0, 0), (1, 1), (1000000, 100)),
    ),
    Exercise(
        "course-shipping-capacity",
        "Minimum daily shipping capacity",
        "hard",
        "data is [weights, days], with nonempty positive weights and positive days. Ship packages in order; on each day load consecutive packages with total weight at most capacity. Return the smallest capacity that finishes within days.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        weights, days = data
        left, right = max(weights), sum(weights)
        while left < right:
            capacity = (left + right) // 2
            used, load = 1, 0
            for weight in weights:
                if load + weight > capacity:
                    used += 1
                    load = 0
                load += weight
            if used <= days:
                right = capacity
            else:
                left = capacity + 1
        return left
        """,
        (
            ([[1, 2, 3, 4, 5], 3], 6),
            ([[3, 2, 2, 4, 1, 4], 3], 6),
            ([[8], 1], 8),
            ([[2, 5, 1], 1], 8),
            ([[2, 5, 1], 10], 5),
        ),
    ),
    Exercise(
        "course-minimum-processing-rate",
        "Minimum hourly processing rate",
        "hard",
        "data is [batches, hours] with a nonempty list of positive batch sizes and hours at least the number of batches. Each hour works on one batch, processing at most rate items; unused time cannot transfer to another batch. Find the minimum positive integer rate.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        batches, hours = data
        left, right = 1, max(batches)
        while left < right:
            rate = (left + right) // 2
            needed = sum((size + rate - 1) // rate for size in batches)
            if needed <= hours:
                right = rate
            else:
                left = rate + 1
        return left
        """,
        (
            ([[3, 6, 7, 11], 8], 4),
            ([[30, 11, 23, 4, 20], 5], 30),
            ([[8], 3], 3),
            ([[1, 1], 2], 1),
            ([[5, 10], 20], 1),
        ),
    ),
    Exercise(
        "course-longest-binary-window",
        "Longest ones after flipping zeros",
        "medium",
        "data is [bits, k], with a list of 0s and 1s and nonnegative k. Return the longest contiguous window containing at most k zeros.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        bits, k = data
        left = zeros = best = 0
        for right, bit in enumerate(bits):
            zeros += bit == 0
            while zeros > k:
                zeros -= bits[left] == 0
                left += 1
            best = max(best, right - left + 1)
        return best
        """,
        (
            ([[1, 0, 1, 1, 0], 1], 4),
            ([[0, 0, 1], 0], 1),
            ([[], 2], 0),
            ([[0, 0], 2], 2),
            ([[1, 1, 1], 0], 3),
        ),
    ),
    Exercise(
        "course-shortest-target-window",
        "Shortest window reaching a sum",
        "medium",
        "data is [nums, target] with nonnegative integers nums and positive target. Return the minimum length of a contiguous nonempty subarray with sum at least target, or 0 if impossible.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        nums, target = data
        left = total = 0
        best = len(nums) + 1
        for right, value in enumerate(nums):
            total += value
            while total >= target:
                best = min(best, right - left + 1)
                total -= nums[left]
                left += 1
        return best if best <= len(nums) else 0
        """,
        (
            ([[2, 3, 1, 2, 4, 3], 7], 2),
            ([[1, 1, 1], 4], 0),
            ([[], 1], 0),
            ([[0, 5, 0], 5], 1),
            ([[1, 2, 3], 6], 3),
        ),
    ),
    Exercise(
        "course-window-average-count",
        "Count windows meeting an average",
        "medium",
        "data is [nums, k, threshold] with positive k <= len(nums) and integer threshold. Count length-k contiguous windows whose arithmetic mean is at least threshold.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        nums, k, threshold = data
        total = sum(nums[:k])
        count = int(total >= threshold * k)
        for index in range(k, len(nums)):
            total += nums[index] - nums[index - k]
            count += total >= threshold * k
        return count
        """,
        (
            ([[1, 2, 3, 4], 2, 3], 1),
            ([[2, 2, 2], 2, 2], 2),
            ([[1], 1, 2], 0),
            ([[-3, -1, 0], 2, -2], 2),
            ([[1, 2, 3], 3, 2], 1),
        ),
    ),
    Exercise(
        "course-moving-floor-average",
        "Moving floor averages",
        "medium",
        "data is [nums, k] with positive k <= len(nums). Return the floor of the arithmetic mean of every consecutive length-k window, in order. Aim for O(n).",
        "algorithms",
        ALGORITHM_SKILLS,
        "nums, k = data\ntotal = sum(nums[:k])\nresult = [total // k]\nfor index in range(k, len(nums)):\n    total += nums[index] - nums[index - k]\n    result.append(total // k)\nreturn result",
        (
            ([[1, 3, 5, 7], 2], [2, 4, 6]),
            ([[1, 2, 3], 2], [1, 2]),
            ([[-1, -2], 2], [-2]),
            ([[9], 1], [9]),
            ([[0, 0], 2], [0]),
        ),
    ),
    Exercise(
        "course-maximum-fixed-window",
        "Maximum fixed-length window sum",
        "medium",
        "data is [nums, k] with positive k <= len(nums). Return the largest sum of any consecutive length-k subarray, allowing negative values.",
        "algorithms",
        ALGORITHM_SKILLS,
        "nums, k = data\ntotal = best = sum(nums[:k])\nfor index in range(k, len(nums)):\n    total += nums[index] - nums[index - k]\n    best = max(best, total)\nreturn best",
        (
            ([[1, 4, 2, 5], 2], 7),
            ([[-5, -2, -4], 2], -6),
            ([[8], 1], 8),
            ([[1, 2, 3], 3], 6),
            ([[9, 1, 2], 1], 9),
        ),
    ),
    Exercise(
        "course-distinct-character-window",
        "Longest window with k distinct characters",
        "medium",
        "data is [text, k], with nonnegative k. Return the length of the longest contiguous substring containing at most k distinct characters.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        text, k = data
        counts = {}
        left = best = 0
        for right, char in enumerate(text):
            counts[char] = counts.get(char, 0) + 1
            while len(counts) > k:
                old = text[left]
                counts[old] -= 1
                if counts[old] == 0:
                    del counts[old]
                left += 1
            best = max(best, right - left + 1)
        return best
        """,
        (
            (["eceba", 2], 3),
            (["aaabb", 1], 3),
            (["abc", 0], 0),
            (["", 3], 0),
            (["abc", 5], 3),
        ),
    ),
    Exercise(
        "course-replace-character-window",
        "Longest uniform text after replacements",
        "medium",
        "data is [text, k] with uppercase ASCII text and nonnegative k. Return the greatest length of a contiguous substring that can be made all one letter by replacing at most k characters.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        text, k = data
        left = largest = best = 0
        counts = {}
        for right, char in enumerate(text):
            counts[char] = counts.get(char, 0) + 1
            largest = max(largest, counts[char])
            while right - left + 1 - largest > k:
                counts[text[left]] -= 1
                left += 1
            best = max(best, right - left + 1)
        return best
        """,
        (
            (["AABABBA", 1], 4),
            (["ABAB", 2], 4),
            (["", 2], 0),
            (["AAA", 0], 3),
            (["ABC", 0], 1),
        ),
    ),
    Exercise(
        "course-balanced-binary-subarray",
        "Longest balanced binary segment",
        "medium",
        "Return the longest contiguous segment length in a list of 0s and 1s containing equally many zeros and ones. Return 0 if none. Aim for O(n).",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        first = {0: -1}
        balance = best = 0
        for index, bit in enumerate(data):
            balance += 1 if bit else -1
            if balance in first:
                best = max(best, index - first[balance])
            else:
                first[balance] = index
        return best
        """,
        (
            ([0, 1, 0], 2),
            ([0, 0, 1, 1, 0, 1], 6),
            ([], 0),
            ([1, 1], 0),
            ([0, 1, 1, 1, 0], 2),
        ),
    ),
    Exercise(
        "course-divisible-subarray-count",
        "Count subarrays divisible by a number",
        "hard",
        "data is [nums, divisor], with positive divisor and integer list nums, including negatives. Count nonempty contiguous subarrays whose sum is divisible by divisor. Aim for O(n).",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        nums, divisor = data
        counts = {0: 1}
        remainder = result = 0
        for value in nums:
            remainder = (remainder + value) % divisor
            result += counts.get(remainder, 0)
            counts[remainder] = counts.get(remainder, 0) + 1
        return result
        """,
        (
            ([[4, 5, 0, -2, -3, 1], 5], 7),
            ([[1, 2, 3], 3], 3),
            ([[], 7], 0),
            ([[0, 0], 2], 3),
            ([[-2, 2], 2], 3),
        ),
    ),
    Exercise(
        "course-product-window-count",
        "Count subarrays below a product limit",
        "hard",
        "data is [nums, limit], with positive integers nums. Count nonempty contiguous subarrays whose product is strictly less than limit. Return 0 if limit <= 1.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        nums, limit = data
        if limit <= 1:
            return 0
        left = result = 0
        product = 1
        for right, value in enumerate(nums):
            product *= value
            while product >= limit:
                product //= nums[left]
                left += 1
            result += right - left + 1
        return result
        """,
        (
            ([[10, 5, 2, 6], 100], 8),
            ([[1, 2, 3], 5], 4),
            ([[], 10], 0),
            ([[1, 1, 1], 2], 6),
            ([[1, 2], 1], 0),
        ),
    ),
    Exercise(
        "course-circular-maximum-sum",
        "Maximum circular subarray sum",
        "hard",
        "data is a nonempty integer list considered circular. Return the largest sum of a contiguous nonempty segment that may wrap around the end, using each element at most once.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        total = sum(data)
        high = low = best_high = best_low = data[0]
        for value in data[1:]:
            high = max(value, high + value)
            low = min(value, low + value)
            best_high = max(best_high, high)
            best_low = min(best_low, low)
        return best_high if best_high < 0 else max(best_high, total - best_low)
        """,
        (
            ([5, -3, 5], 10),
            ([1, -2, 3, -2], 3),
            ([-3, -2, -5], -2),
            ([7], 7),
            ([2, 3, 4], 9),
        ),
    ),
    Exercise(
        "course-minimum-subarray-sum",
        "Minimum contiguous subarray sum",
        "medium",
        "Return the smallest sum of any nonempty contiguous subarray of a nonempty integer list data. Aim for O(n).",
        "algorithms",
        ALGORITHM_SKILLS,
        "current = best = data[0]\nfor value in data[1:]:\n    current = min(value, current + value)\n    best = min(best, current)\nreturn best",
        (
            ([3, -4, 2, -3], -5),
            ([2, 3], 2),
            ([-1, -2, -3], -6),
            ([0], 0),
            ([5, -2, -1, 10], -3),
        ),
    ),
    Exercise(
        "course-increasing-subsequence-count",
        "Count longest increasing subsequences",
        "hard",
        "Given an integer list, count longest strictly increasing subsequences, distinguished by their chosen indices. Return 0 for an empty list.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        if not data:
            return 0
        lengths = [1] * len(data)
        counts = [1] * len(data)
        for i, value in enumerate(data):
            for j in range(i):
                if data[j] >= value:
                    continue
                candidate = lengths[j] + 1
                if candidate > lengths[i]:
                    lengths[i] = candidate
                    counts[i] = counts[j]
                elif candidate == lengths[i]:
                    counts[i] += counts[j]
        best = max(lengths)
        return sum(count for count, length in zip(counts, lengths) if length == best)
        """,
        (([1, 3, 5, 4, 7], 2), ([2, 2, 2], 3), ([], 0), ([1, 2, 3], 1), ([3, 2, 1], 3)),
    ),
    Exercise(
        "course-variable-step-ways",
        "Count ways with allowed step sizes",
        "medium",
        "data is [distance, steps] with nonnegative integer distance and a list of positive step sizes. Count ordered sequences of steps summing to distance, ignoring duplicate sizes. There is one empty sequence for distance zero.",
        "algorithms",
        ALGORITHM_SKILLS,
        "distance, steps = data\nsteps = set(steps)\nways = [1] + [0] * distance\nfor total in range(1, distance + 1):\n    ways[total] = sum(ways[total - step] for step in steps if step <= total)\nreturn ways[distance]",
        (
            ([4, [1, 3, 4]], 4),
            ([5, [2]], 0),
            ([0, []], 1),
            ([3, [1, 1]], 1),
            ([6, [2, 3]], 2),
        ),
    ),
    Exercise(
        "course-coin-combination-count",
        "Count unordered coin combinations",
        "medium",
        "data is [amount, coins], nonnegative amount and positive coin values. Count multisets of coins with total amount, allowing unlimited coins of each distinct value. Order does not matter.",
        "algorithms",
        ALGORITHM_SKILLS,
        "amount, coins = data\nways = [1] + [0] * amount\nfor coin in set(coins):\n    for value in range(coin, amount + 1):\n        ways[value] += ways[value - coin]\nreturn ways[amount]",
        (
            ([5, [1, 2, 5]], 4),
            ([3, [2]], 0),
            ([0, []], 1),
            ([4, [1, 1, 2]], 3),
            ([6, [2, 3]], 2),
        ),
    ),
    Exercise(
        "course-fewest-perfect-squares",
        "Fewest squares forming an integer",
        "hard",
        "Given a nonnegative integer data, return the minimum count of positive perfect squares whose sum equals data. Return 0 for zero.",
        "algorithms",
        ALGORITHM_SKILLS,
        "from math import isqrt\nbest = [0] + [data] * data\nfor value in range(1, data + 1):\n    best[value] = 1 + min(best[value - n * n] for n in range(1, isqrt(value) + 1))\nreturn best[data]",
        ((12, 3), (13, 2), (0, 0), (1, 1), (7, 4)),
    ),
    Exercise(
        "course-circle-nonadjacent-sum",
        "Maximum nonadjacent sum on a circle",
        "hard",
        "data contains nonnegative integer values positioned on a circle. Select values with no adjacent pair, including first and last. Return the maximum sum; one element may be selected when it is the only element.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        def linear(values):
            previous = current = 0
            for value in values:
                previous, current = current, max(current, previous + value)
            return current
        if len(data) <= 1:
            return sum(data)
        return max(linear(data[:-1]), linear(data[1:]))
        """,
        (([2, 3, 2], 3), ([1, 2, 3, 1], 4), ([], 0), ([8], 8), ([5, 1, 1, 5], 6)),
    ),
    Exercise(
        "course-equal-sum-partition",
        "Partition into two equal sums",
        "medium",
        "Return whether a list of nonnegative integers can be split into two disjoint groups of equal sum, using every item exactly once. An empty group is allowed.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        total = sum(data)
        if total % 2:
            return False
        target = total // 2
        reachable = {0}
        for value in data:
            reachable |= {subtotal + value for subtotal in reachable if subtotal + value <= target}
        return target in reachable
        """,
        (
            ([1, 5, 11, 5], True),
            ([1, 2, 3, 5], False),
            ([], True),
            ([0], True),
            ([2, 2, 3, 5], False),
        ),
    ),
    Exercise(
        "course-sign-expression-count",
        "Count signed expressions for a target",
        "hard",
        "data is [nums, target]. Assign + or - independently to every integer in nums. Count assignments whose signed sum equals target, including separate +0 and -0 choices.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        nums, target = data
        counts = {0: 1}
        for value in nums:
            next_counts = {}
            for subtotal, count in counts.items():
                for signed in (value, -value):
                    key = subtotal + signed
                    next_counts[key] = next_counts.get(key, 0) + count
            counts = next_counts
        return counts.get(target, 0)
        """,
        (
            ([[1, 1, 1, 1, 1], 3], 5),
            ([[0, 0], 0], 4),
            ([[], 0], 1),
            ([[], 2], 0),
            ([[2, 3], 1], 1),
        ),
    ),
    Exercise(
        "course-palindrome-insertions",
        "Minimum insertions for a palindrome",
        "hard",
        "Return the minimum number of characters that must be inserted anywhere in string data to make it a palindrome.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        n = len(data)
        best = [[0] * n for _ in range(n)]
        for width in range(2, n + 1):
            for left in range(n - width + 1):
                right = left + width - 1
                if data[left] == data[right]:
                    best[left][right] = best[left + 1][right - 1]
                else:
                    best[left][right] = 1 + min(best[left + 1][right], best[left][right - 1])
        return best[0][-1] if n else 0
        """,
        (("mbadm", 2), ("zzazz", 0), ("", 0), ("a", 0), ("abc", 2)),
    ),
    Exercise(
        "course-common-subsequence-length",
        "Longest common subsequence length",
        "medium",
        "data contains two strings. Return the greatest length of a sequence of characters appearing in order within both strings; characters need not be contiguous.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        first, second = data
        previous = [0] * (len(second) + 1)
        for char in first:
            current = [0]
            for j, other in enumerate(second, 1):
                current.append(previous[j - 1] + 1 if char == other else max(previous[j], current[-1]))
            previous = current
        return previous[-1]
        """,
        (
            (["abcde", "ace"], 3),
            (["abc", "def"], 0),
            (["", "x"], 0),
            (["abc", "abc"], 3),
            (["aab", "aba"], 2),
        ),
    ),
    Exercise(
        "course-longest-palindrome-text",
        "Longest palindromic substring",
        "medium",
        "Return the longest contiguous palindromic substring of string data, choosing the earliest starting index if several have the same length. Empty input returns an empty string.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        start = length = 0
        for center in range(len(data)):
            for left, right in ((center, center), (center, center + 1)):
                while 0 <= left and right < len(data) and data[left] == data[right]:
                    candidate = right - left + 1
                    if candidate > length or candidate == length and left < start:
                        start, length = left, candidate
                    left -= 1
                    right += 1
        return data[start:start + length]
        """,
        (("babad", "bab"), ("cbbd", "bb"), ("", ""), ("a", "a"), ("aaaa", "aaaa")),
    ),
    Exercise(
        "course-longest-consecutive-values",
        "Longest consecutive integer sequence",
        "medium",
        "Return the largest number of consecutive distinct integer values present anywhere in list data, regardless of their original positions. Duplicates do not increase the length. Aim for O(n).",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        values = set(data)
        best = 0
        for value in values:
            if value - 1 in values:
                continue
            end = value + 1
            while end in values:
                end += 1
            best = max(best, end - value)
        return best
        """,
        (
            ([100, 4, 200, 1, 3, 2], 4),
            ([1, 2, 0, 1], 3),
            ([], 0),
            ([5], 1),
            ([-2, -1, 0, 8], 3),
        ),
    ),
    Exercise(
        "course-meeting-room-count",
        "Minimum meeting rooms",
        "medium",
        "data is a list of nonempty half-open meeting intervals [start, end). Return the smallest number of rooms needed so meetings sharing time do not use the same room.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        from heapq import heappop, heappush
        ends = []
        best = 0
        for start, end in sorted(data):
            while ends and ends[0] <= start:
                heappop(ends)
            heappush(ends, end)
            best = max(best, len(ends))
        return best
        """,
        (
            ([[0, 30], [5, 10], [15, 20]], 2),
            ([[0, 1], [1, 2]], 1),
            ([], 0),
            ([[1, 4], [2, 5], [3, 6]], 3),
            ([[-3, 0], [-2, -1], [0, 2]], 2),
        ),
    ),
    Exercise(
        "course-max-nonoverlap-meetings",
        "Select the most nonoverlapping meetings",
        "medium",
        "data is a list of nonempty half-open intervals [start, end). Return the maximum number of meetings that can be selected without overlap. Endpoints that touch are allowed.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        end = None
        count = 0
        for start, finish in sorted(data, key=lambda interval: interval[1]):
            if end is None or start >= end:
                end = finish
                count += 1
        return count
        """,
        (
            ([[0, 4], [1, 2], [2, 3], [3, 5]], 3),
            ([[0, 1], [1, 2]], 2),
            ([], 0),
            ([[1, 4], [2, 3]], 1),
            ([[-4, -2], [-2, 0], [-3, 2]], 2),
        ),
    ),
    Exercise(
        "course-minimum-interval-points",
        "Minimum points covering intervals",
        "medium",
        "data is a list of closed integer intervals [start, end]. Choose integer points so that each interval contains at least one chosen point. Return the minimum number of points needed.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        point = None
        count = 0
        for start, end in sorted(data, key=lambda interval: interval[1]):
            if point is None or start > point:
                point = end
                count += 1
        return count
        """,
        (
            ([[1, 3], [2, 4], [5, 6]], 2),
            ([[1, 2], [2, 3]], 1),
            ([], 0),
            ([[2, 2]], 1),
            ([[-3, -1], [0, 1], [1, 4]], 2),
        ),
    ),
    Exercise(
        "course-minimum-cover-segments",
        "Cover a target interval",
        "hard",
        "data is [segments, target], where target is a nonnegative integer and segments are closed [start, end] intervals on the number line. Return the minimum number of segments whose union covers every real point in [0, target], or -1 if impossible. For target zero return 0.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        segments, target = data
        segments = sorted(segments)
        covered = count = index = 0
        while covered < target:
            farthest = covered
            while index < len(segments) and segments[index][0] <= covered:
                farthest = max(farthest, segments[index][1])
                index += 1
            if farthest == covered:
                return -1
            covered = farthest
            count += 1
        return count
        """,
        (
            ([[[0, 3], [2, 5], [3, 7]], 7], 2),
            ([[[0, 1], [2, 4]], 4], -1),
            ([[], 0], 0),
            ([[], 1], -1),
            ([[[-2, 10], [0, 3]], 5], 1),
        ),
    ),
    Exercise(
        "course-next-greater-value",
        "Next strictly greater value",
        "medium",
        "For each integer in list data, return the first strictly greater value to its right, or None if no such value exists. Aim for O(n).",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        result = [None] * len(data)
        pending = []
        for index, value in enumerate(data):
            while pending and data[pending[-1]] < value:
                result[pending.pop()] = value
            pending.append(index)
        return result
        """,
        (
            ([2, 1, 2, 4, 3], [4, 2, 4, None, None]),
            ([3, 2, 1], [None, None, None]),
            ([], []),
            ([5], [None]),
            ([-2, -1], [-1, None]),
        ),
    ),
    Exercise(
        "course-warmer-day-waits",
        "Days until a warmer reading",
        "medium",
        "data is a list of daily integer temperatures. For each day, return the number of days until the next strictly warmer temperature, or 0 if there is none.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        result = [0] * len(data)
        stack = []
        for day, temperature in enumerate(data):
            while stack and data[stack[-1]] < temperature:
                old_day = stack.pop()
                result[old_day] = day - old_day
            stack.append(day)
        return result
        """,
        (
            ([73, 74, 75, 71, 69, 72, 76, 73], [1, 1, 4, 2, 1, 1, 0, 0]),
            ([5, 4, 3], [0, 0, 0]),
            ([], []),
            ([9], [0]),
            ([0, 0, 1], [2, 1, 0]),
        ),
    ),
    Exercise(
        "course-stock-price-span",
        "Consecutive price span",
        "medium",
        "For each daily price in integer list data, return the count of consecutive days ending on that day whose prices are less than or equal to that day's price. Aim for O(n).",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        stack = []
        result = []
        for price in data:
            span = 1
            while stack and stack[-1][0] <= price:
                span += stack.pop()[1]
            stack.append((price, span))
            result.append(span)
        return result
        """,
        (
            ([100, 80, 60, 70, 60, 75, 85], [1, 1, 1, 2, 1, 4, 6]),
            ([1, 2, 3], [1, 2, 3]),
            ([], []),
            ([5, 5], [1, 2]),
            ([3, 2, 1], [1, 1, 1]),
        ),
    ),
    Exercise(
        "course-postfix-evaluation",
        "Evaluate a postfix expression",
        "medium",
        "data is a valid list of decimal integer strings and postfix operators '+', '-', '*', and '//'. Return the integer result, using Python floor division. All divisors are nonzero.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        stack = []
        for token in data:
            if token not in ('+', '-', '*', '//'):
                stack.append(int(token))
                continue
            right, left = stack.pop(), stack.pop()
            if token == '+':
                stack.append(left + right)
            elif token == '-':
                stack.append(left - right)
            elif token == '*':
                stack.append(left * right)
            else:
                stack.append(left // right)
        return stack[-1]
        """,
        (
            (["2", "3", "+", "4", "*"], 20),
            (["8", "3", "-"], 5),
            (["7"], 7),
            (["-8", "3", "//"], -3),
            (["1", "2", "+", "3", "4", "+", "*"], 21),
        ),
    ),
    Exercise(
        "course-decode-repetition-text",
        "Decode nested repeated text",
        "medium",
        "data is a valid encoded string containing lowercase ASCII letters and expressions count[text], where count is a positive integer and brackets may nest. Expand all repetitions and return the decoded string.",
        "algorithms",
        STRUCTURE_SKILLS,
        """
        stack = []
        count = 0
        text = ''
        for char in data:
            if char.isdigit():
                count = count * 10 + int(char)
            elif char == '[':
                stack.append((text, count))
                text, count = '', 0
            elif char == ']':
                prefix, repeats = stack.pop()
                text = prefix + text * repeats
            else:
                text += char
        return text
        """,
        (
            ("3[a2[c]]", "accaccacc"),
            ("2[ab]c", "ababc"),
            ("", ""),
            ("xyz", "xyz"),
            ("10[a]", "aaaaaaaaaa"),
        ),
    ),
    Exercise(
        "course-minimum-permutation-swaps",
        "Minimum swaps to sort a permutation",
        "medium",
        "data is a permutation of integers 1 through len(data). Return the minimum number of swaps of arbitrary positions needed to sort it ascending.",
        "algorithms",
        ALGORITHM_SKILLS,
        """
        values = list(data)
        swaps = 0
        for index in range(len(values)):
            while values[index] != index + 1:
                destination = values[index] - 1
                values[index], values[destination] = values[destination], values[index]
                swaps += 1
        return swaps
        """,
        (([4, 3, 1, 2], 3), ([2, 1, 3], 1), ([], 0), ([1], 0), ([1, 2, 3], 0)),
    ),
)
