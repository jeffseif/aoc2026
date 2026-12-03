import dataclasses
import typing

import aoc2026


@dataclasses.dataclass(frozen=True)
class XY:
    idx: int
    jdx: int

    def __repr__(self) -> str:
        return f"{self.idx:d}/{self.jdx:d}"

    def __add__(self, other: XY) -> XY:
        return XY(idx=self.idx + other.idx, jdx=self.jdx + other.jdx)


@dataclasses.dataclass
class Puzzle:
    xys: set[XY]

    @classmethod
    def from_path_to_input(cls, path_to_input: str) -> typing.Self:
        with open(file=path_to_input) as f:
            xys = {
                XY(idx=idx, jdx=jdx)
                for idx, line in enumerate(f.readlines())
                for jdx, char in enumerate(line.strip())
                if char == "#"
            }
        return cls(xys=xys)

    @property
    def regular_square_count(self) -> int:
        count = 0
        for left in self.xys:
            for distance in range(1, 150):
                if (
                    (left + XY(0, distance) in self.xys)
                    and (left + XY(distance, 0) in self.xys)
                    and (left + XY(distance, distance) in self.xys)
                ):
                    count += 1
        return count

    @property
    def all_square_count(self) -> int:
        count = 0
        for left in self.xys:
            for distance in range(1, 150):
                for rot in range(-distance, distance):
                    if (
                        (left + XY(+rot, distance) in self.xys)
                        and (left + XY(distance + rot, distance - rot) in self.xys)
                        and (left + XY(distance, -rot) in self.xys)
                    ):
                        count += 1
        return count


@aoc2026.expects(361)
def part_one(path_to_input: str) -> int:
    puzzle = Puzzle.from_path_to_input(path_to_input=path_to_input)
    return puzzle.regular_square_count


@aoc2026.skip_slow
@aoc2026.expects(1880)
def part_two(path_to_input: str) -> int:
    puzzle = Puzzle.from_path_to_input(path_to_input=path_to_input)
    return puzzle.all_square_count
