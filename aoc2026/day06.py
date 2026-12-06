import collections
import dataclasses
import functools
import math
import typing

import aoc2026


@dataclasses.dataclass
class Matrix:
    array: tuple[tuple[float, ...], ...]

    @classmethod
    def for_affine(
        cls, flip: tuple[bool, bool], translate: tuple[float, float], transpose: bool
    ) -> typing.Self:
        scale_i, scale_j = (1 - 2 * f for f in flip)
        translate_i, translate_j = translate

        i_row = (scale_i, 0, translate_j if transpose else translate_i)
        j_row = (0, scale_j, translate_i if transpose else translate_j)

        return cls(array=(j_row, i_row) if transpose else (i_row, j_row))

    @property
    def T(self) -> Matrix:
        return Matrix(array=tuple(zip(*self.array, strict=True)))

    @property
    def homogeneous(self) -> Matrix:
        (row,) = self.array
        return Matrix(array=((*row, 1),))

    def __matmul__(self, other: Matrix) -> Matrix:
        return Matrix(
            array=tuple(
                tuple(math.sumprod(row, col) for row in self.array)
                for col in other.T.array
            ),
        )

    def __sub__(self, other: Matrix) -> Matrix:
        return Matrix(
            array=tuple(
                tuple(value - other.array[idx][jdx] for jdx, value in enumerate(row))
                for idx, row in enumerate(self.array)
            ),
        )

    @property
    def squash(self) -> tuple[float, ...]:
        (row,) = self.array
        return row


@dataclasses.dataclass
class Graph:
    adjacents: dict[int, set[int]]

    @classmethod
    def from_lines(cls, lines: list[str]) -> typing.Self:
        adjacents: collections.defaultdict[int, set[int]] = collections.defaultdict(set)
        for line in lines:
            left, _, rights = line.partition("-")
            for right in rights.split(","):
                adjacents[int(left)].add(int(right))
                adjacents[int(right)].add(int(left))
        return cls(adjacents=dict(adjacents))

    @functools.cached_property
    def corners(self) -> set[int]:
        return {
            node for node, neighbors in self.adjacents.items() if len(neighbors) == 2
        }

    @functools.cached_property
    def edges(self) -> set[int]:
        return {
            node for node, neighbors in self.adjacents.items() if len(neighbors) == 3
        }

    @property
    def eroded(self) -> typing.Self:
        exclusions = self.corners | self.edges
        adjacents = {
            left: rights - exclusions
            for left, rights in self.adjacents.items()
            if left not in exclusions
        }
        return dataclasses.replace(self, adjacents=adjacents)

    @functools.cached_property
    def center(self) -> int:
        graph = self
        while len(graph.adjacents) > 1:
            graph = graph.eroded
        (node,) = graph.adjacents
        return node

    @functools.cached_property
    def boundary(self) -> list[int]:
        left = min(self.corners)
        _, right = sorted(self.adjacents[left])
        ordered = collections.deque([left, right])
        unordered = (self.edges | self.corners) - set(ordered)

        while unordered:
            (left,) = self.adjacents[left] & unordered
            (right,) = self.adjacents[right] & unordered
            ordered.appendleft(left)
            ordered.append(right)
            unordered -= {left, right}
        return list(reversed(ordered))

    @property
    def size(self) -> int:
        return int(len(self.adjacents) ** 0.5) - 1

    def get_side(self, node: int) -> int:
        assert node in self.boundary
        return self.boundary.index(node) // self.size

    def get_depth(self, node: int) -> int:
        graph, depth = self, 0
        while node not in (graph.edges | graph.corners):
            graph = graph.eroded
            depth += 1
        return depth

    def get_edge_twin(self, node: int) -> int:
        while self.get_depth(node=node) > 0:
            node = min(self.adjacents[node], key=self.get_depth)
        return node

    def get_coordinates(self, node: int) -> Matrix:
        depth = self.get_depth(node=node)
        edge = self.get_edge_twin(node=node)
        side = self.get_side(node=edge)
        offset = self.boundary.index(edge)
        if side == 0:
            idx = depth
            jdx = offset % self.size
        elif side == 1:
            idx = offset % self.size
            jdx = self.size - depth
        elif side == 2:
            idx = self.size - depth
            jdx = (self.size - offset) % self.size
        else:
            idx = (self.size - offset) % self.size
            jdx = depth

        return Matrix(array=((idx, jdx),)).homogeneous


@aoc2026.expects(1555)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        graph = Graph.from_lines(lines=f.readlines())
    return graph.center


node_to_coordinates = {
    1: Matrix(((47, 30),)),
    2: Matrix(((29, 59),)),
    3: Matrix(((56, 35),)),
}


@aoc2026.expects("30,50")
def part_two(path_to_input: str) -> str:
    with open(file=path_to_input) as f:
        graph = Graph.from_lines(lines=f.readlines())

    for flip_i in (False, True):
        for flip_j in (False, True):
            for transpose in (False, True):
                transform = Matrix.for_affine(
                    flip=(flip_i, flip_j), translate=(0, 0), transpose=transpose
                )
                translates = {
                    (expected - transform @ graph.get_coordinates(node=node).T).squash
                    for node, expected in node_to_coordinates.items()
                }
                try:
                    (translate,) = translates
                except ValueError:
                    continue
                else:
                    assert len(translate) == 2
                    transform = Matrix.for_affine(
                        flip=(flip_i, flip_j),
                        translate=translate,
                        transpose=transpose,
                    )

                    coordinates = (
                        transform @ graph.get_coordinates(node=2026).T
                    ).squash
                    return ",".join(map(str, coordinates))
    raise NotImplementedError()
