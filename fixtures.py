from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Case:
    name: str
    arguments: tuple
    expected: object


@dataclass(frozen=True)
class Candidate:
    name: str
    function: Callable | None = None
    invalid_source: str | None = None


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def omit_touching_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start < merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def longest_run(values):
    longest = current = 0
    for index, value in enumerate(values):
        current = current + 1 if index and value == values[index - 1] else 1
        longest = max(longest, current)
    return longest


def assumes_nonempty(values):
    values[0]
    return longest_run(values)


PROBLEMS = {
    "merge_intervals": (
        (
            Case("empty", ([],), []),
            Case("overlap_and_unsorted", ([[5, 8], [1, 3], [2, 6]],), [[1, 8]]),
            Case("touching", ([[1, 3], [3, 4]],), [[1, 4]]),
            Case("separate", ([[1, 2], [3, 4]],), [[1, 2], [3, 4]]),
        ),
        (
            Candidate("reference", merge_intervals),
            Candidate("strict_overlap_bug", omit_touching_intervals),
            Candidate("missing_colon", invalid_source="def merge_intervals(intervals)\n    return []\n"),
        ),
    ),
    "longest_equal_run": (
        (
            Case("empty", ([],), 0),
            Case("single", ([1],), 1),
            Case("multiple_runs", ([7, 7, 2, 2, 2, 7],), 3),
            Case("separated_repeats", ([8, 2, 8, 2],), 1),
        ),
        (Candidate("reference", longest_run), Candidate("index_error_on_empty", assumes_nonempty)),
    ),
}
