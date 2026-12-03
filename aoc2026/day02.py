import enum
import itertools
import typing

import aoc2026


class Waypoint(enum.IntEnum):
    @staticmethod
    def _generate_next_value_(
        name: str, start: int, count: int, last_values: list[int]
    ) -> int:
        return count

    R = enum.auto()
    O = enum.auto()
    Y = enum.auto()
    G = enum.auto()
    B = enum.auto()
    V = enum.auto()

    @classmethod
    def from_name(cls, name: str) -> typing.Self:
        return cls[name.upper()]


def get_distance(start: Waypoint, end: Waypoint):
    if start == end:
        return len(Waypoint)
    else:
        return (end.value - start.value) % len(Waypoint)


@aoc2026.expects(3880)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        waypoints = map(Waypoint.from_name, f.readline().strip())

    return sum(
        get_distance(start=start, end=end)
        for start, end in itertools.pairwise(itertools.chain([Waypoint.R], waypoints))
    )


@aoc2026.expects(6391)
def part_two(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        waypoints = map(Waypoint.from_name, f.readline().strip())
    long_waypoints = sorted(
        waypoints,
        key=lambda w: len(Waypoint) if w == Waypoint.R else w.value,
        reverse=True,
    )
    return sum(
        get_distance(start=start, end=end)
        for start, end in itertools.pairwise(
            itertools.chain([Waypoint.R], long_waypoints)
        )
    )
