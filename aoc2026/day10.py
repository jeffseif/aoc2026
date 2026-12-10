import collections
import dataclasses
import functools
import itertools
import typing

import aoc2026


@functools.cache
def get_neighbors(coords: complex) -> set[complex]:
    return {
        coords - 1,
        coords + 1,
        coords - 1j,
        coords + 1j,
    }


@dataclasses.dataclass
class Map:
    paths: set[complex]
    robots: set[complex]
    safes: set[complex]

    @classmethod
    def from_lines(cls, lines: list[str]) -> typing.Self:
        paths: set[complex] = set()
        robots: set[complex] = set()
        safes: set[complex] = set()
        for idx, line in enumerate(lines):
            for jdx, char in enumerate(line.strip()):
                coord = complex(real=idx, imag=jdx)
                if char == ".":
                    paths.add(coord)
                elif char == "@":
                    paths.add(coord)
                    robots.add(coord)
                elif char == "S":
                    paths.add(coord)
                    safes.add(coord)
        return cls(paths=paths, robots=robots, safes=safes)

    @functools.cached_property
    def graphs(self) -> list[set[complex]]:
        graphs = {idx: {path} for idx, path in enumerate(sorted(self.paths, key=abs))}
        previous = len(graphs)
        while True:
            for (_, left), (jdx, right) in itertools.combinations(
                sorted(graphs.items()), r=2
            ):
                left_neighbors = {
                    neighbor
                    for coords in left
                    for neighbor in get_neighbors(coords=coords)
                } - left
                if left_neighbors.intersection(right):
                    left |= right
                    _ = graphs.pop(jdx)
                    break

            if len(graphs) < previous:
                previous = len(graphs)
            else:
                return list(graphs.values())

    def walk(self, robot: complex) -> int:
        (graph,) = (graph for graph in self.graphs if robot in graph)
        (safe,) = set(self.safes).intersection(graph)

        seen = {robot}
        queue = collections.deque(((robot, 0),))

        while queue:
            node, length = queue.popleft()
            length += 1
            for neighbor in graph.intersection(get_neighbors(coords=node)) - seen:
                if neighbor == safe:
                    return length
                seen.add(node)
                queue.append((neighbor, length))
        raise ValueError(robot)


@aoc2026.skip_slow
@aoc2026.expects(63951003648)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        blocks = f.read().split("\n\n")
        maps = [Map.from_lines(block.split("\n")) for block in blocks]
    product = 1
    for m in maps:
        length = sum(m.walk(robot=robot) for robot in m.robots)
        product *= length
    return product


@aoc2026.expects(0)
def part_two(path_to_input: str) -> int:
    return 0
