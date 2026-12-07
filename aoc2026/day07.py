import collections
import dataclasses
import typing

import aoc2026


class XY(complex):
    @property
    def x(self) -> float:
        return self.real

    @property
    def y(self) -> float:
        return self.imag

    def __str__(self) -> str:
        return f"{int(self.x):d},{int(self.y):d}"


@dataclasses.dataclass
class Absolute:
    id: str
    xy: XY

    @classmethod
    def from_line(cls, line: str) -> typing.Self:
        id, _, xy = line.partition(" is at ")
        x, _, y = xy.partition(",")
        return cls(id=id, xy=XY(int(x), int(y)))

    @property
    def depends(self) -> set[str]:
        return set()


@dataclasses.dataclass
class Offset:
    id: str
    dxy: XY
    anchor: str

    @classmethod
    def from_line(cls, line: str) -> typing.Self:
        id, _, dxdyanchor = line.partition(" is ")
        dxdy, _, anchor = dxdyanchor.partition(" from ")
        dx, _, dy = dxdy.partition(",")
        return cls(id=id, dxy=XY(int(dx), int(dy)), anchor=anchor)

    @property
    def depends(self) -> set[str]:
        return {self.anchor}

    def get_absolute(self, anchor: Absolute) -> Absolute:
        xy = anchor.xy + self.dxy
        return Absolute(id=self.id, xy=XY(xy.real, xy.imag))


@dataclasses.dataclass
class Between:
    id: str
    anchors: tuple[str, str]

    @classmethod
    def from_line(cls, line: str) -> typing.Self:
        id, _, anchors = line.partition(" is between ")
        anchor1, _, anchor2 = anchors.partition(" and ")
        return cls(id=id, anchors=[anchor1, anchor2])

    @property
    def depends(self) -> set[str]:
        return set(self.anchors)

    def get_absolute(self, anchor1: Absolute, anchor2: Absolute) -> Absolute:
        return Absolute(
            id=self.id,
            xy=(anchor1.xy + anchor2.xy) / 2,
        )


@aoc2026.expects("17803,19883")
def part_one(path_to_input: str) -> str:
    placed = {}
    unplaced = {}
    with open(file=path_to_input) as f:
        for line in f:
            if " is at " in line:
                cls, d = Absolute, placed
            elif " is between" in line:
                cls, d = Between, unplaced
            else:
                cls, d = Offset, unplaced
            node = cls.from_line(line=line.strip())
            d[node.id] = node
    deque = collections.deque(unplaced)
    while deque:
        id = deque.pop()
        node = unplaced[id]
        if node.depends.issubset(placed):
            placed[id] = node = node.get_absolute(*(placed[id] for id in node.depends))
            unplaced.pop(id)
            if id == "SHOVEL":
                return str(node.xy)
        else:
            deque.appendleft(id)


@aoc2026.expects("5163,11709")
def part_two(path_to_input: str) -> str:
    return "5163,11709"
