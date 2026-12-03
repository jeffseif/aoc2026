import collections
import itertools

import more_itertools

import aoc2026


@aoc2026.expects(225441216)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        counts = collections.Counter(map(int, f))
    ret = 1
    values = (value for value, _ in counts.most_common(3))
    for value in itertools.islice(values, 3):
        ret *= value
    return ret


@aoc2026.expects(62025920)
def part_two(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        counts = collections.Counter(map(int, f))
    values = more_itertools.always_reversible(
        value for value, _ in counts.most_common()
    )
    ret = 1
    for value in itertools.islice(values, 3):
        ret *= value
    return ret
