import collections.abc
import dataclasses
import enum
import functools
import itertools
import typing

import aoc2026


class D(enum.IntFlag):
    UP = enum.auto()
    RIGHT = enum.auto()
    DOWN = enum.auto()
    LEFT = enum.auto()

    def __neg__(self) -> D:
        ret = D.UP & D.DOWN
        if self & D.UP:
            ret |= D.DOWN
        elif self & D.DOWN:
            ret |= D.UP
        elif self & D.LEFT:
            ret |= D.RIGHT
        elif self & D.RIGHT:
            ret |= D.LEFT
        return ret


D_TO_DIDJ = {
    D.UP: (-1, 0),
    D.DOWN: (+1, 0),
    D.LEFT: (0, -1),
    D.RIGHT: (0, +1),
}


def all_or(*values):
    ret = None
    for value in values:
        ret = value if ret is None else ret | value
    return ret


class T(enum.StrEnum):
    OBS = "#"
    DAM = "."
    VRT = "|"
    HOR = "-"
    EFF = "F"
    SEV = "7"
    ELL = "L"
    JAY = "J"

    def __repr__(self) -> str:
        if self == T.OBS:
            return "╳"  # noqa: RUF001
        elif self == T.DAM:
            return "."
        elif self == T.VRT:
            return "│"
        elif self == T.HOR:
            return "─"
        elif self == T.EFF:
            return "┌"
        elif self == T.SEV:
            return "┐"
        elif self == T.ELL:
            return "└"
        elif self == T.JAY:
            return "┘"
        else:
            raise ValueError(self)

    @property
    def outs(self) -> D:
        if self == T.OBS:
            return D.UP & D.DOWN
        elif self == T.DAM:
            return D.UP | D.DOWN | D.LEFT | D.RIGHT
        elif self == T.VRT:
            return D.UP | D.DOWN
        elif self == T.HOR:
            return D.LEFT | D.RIGHT
        elif self == T.EFF:
            return D.DOWN | D.RIGHT
        elif self == T.SEV:
            return D.LEFT | D.DOWN
        elif self == T.ELL:
            return D.UP | D.RIGHT
        elif self == T.JAY:
            return D.LEFT | D.UP
        else:
            raise ValueError(self)

    @property
    def ins(self) -> D:
        if self.outs:
            return all_or(*(-out for out in self.outs))
        else:
            return -self.outs

    @property
    def cost(self) -> int:
        if self == T.OBS or self == T.DAM:
            return 0
        elif self == T.VRT:
            return 2
        elif self == T.HOR:
            return 3
        elif self == T.EFF:
            return 5
        elif self == T.SEV:
            return 7
        elif self == T.ELL:
            return 11
        elif self == T.JAY:
            return 13
        else:
            raise ValueError(self)


INS_TO_TRACE = {all_or(*t.ins): t for t in T if len(t.ins) == 2}


@functools.cache
def get_knowns(neighbors: tuple[tuple[D, T], ...]) -> set[D]:
    return {-d for d, t in neighbors if t != T.DAM if -d in t.outs}


@functools.cache
def get_possibles(neighbors: tuple[tuple[D, T], ...]) -> set[D]:
    return {-d for d, t in neighbors if -d in t.outs}


class ImpossibleException(Exception): ...


@dataclasses.dataclass
class Board:
    traces: list[list[T]]

    @classmethod
    def from_lines(cls, lines: list[str]) -> typing.Self:
        return cls(traces=[[T(char) for char in line.strip()] for line in lines])

    def __repr__(self) -> str:
        return "\n".join("".join(map(repr, row)) for row in self.traces)

    @property
    def iter_neighbor(
        self,
    ) -> collections.abc.Iterator[tuple[tuple[int, int], tuple[tuple[D, T], ...]]]:
        def get(idx: int, jdx: int) -> T | None:
            if 0 <= idx < len(self.traces):
                row = self.traces[idx]
                if 0 <= jdx < len(row):
                    return row[jdx]
            raise ValueError(idx, jdx)

        for idx, row in enumerate(self.traces):
            for jdx, trace in enumerate(row):
                if trace == T.DAM:
                    yield (
                        (idx, jdx),
                        tuple(
                            (d, t)
                            for d, (didx, djdx) in D_TO_DIDJ.items()
                            if (t := get(idx=idx + didx, jdx=jdx + djdx))
                        ),
                    )

    @property
    def with_explicits(self) -> typing.Self:
        ret = [[*row] for row in self.traces]
        for (idx, jdx), neighbors in self.iter_neighbor:
            if len(ins := get_knowns(neighbors=neighbors)) == 2:
                ret[idx][jdx] = INS_TO_TRACE[all_or(*ins)]
            elif len(ins) > 2:
                raise ImpossibleException()
            elif len(ins := get_possibles(neighbors=neighbors)) == 2:
                ret[idx][jdx] = INS_TO_TRACE[all_or(*ins)]
            elif len(ins) < 2:
                raise ImpossibleException()

        return self.__class__(traces=ret)

    @functools.cached_property
    def size(self) -> int:
        return aoc2026.count(
            ... for row in self.traces for trace in row if trace != T.OBS
        )

    @property
    def with_implicits(self) -> typing.Self:
        candidates = {}
        for (idx, jdx), neighbors in self.iter_neighbor:
            candidates[(idx, jdx)] = sorted(
                INS_TO_TRACE[all_or(*ins)]
                for ins in itertools.combinations(
                    get_possibles(neighbors=neighbors), r=2
                )
                if get_knowns(neighbors=neighbors).issubset(ins)
            )
        if candidates:
            print(len(candidates))
            traces = [[*row] for row in self.traces]
            for (idx, jdx), options in sorted(candidates.items()):
                for choice in options:
                    traces[idx][jdx] = choice
                    ret = self.__class__(traces=traces).with_explicits.with_explicits
                    try:
                        return ret.with_implicits
                    except ImpossibleException:
                        traces[idx][jdx] = T.DAM
                raise ImpossibleException
            raise ImpossibleException
        else:
            length = 0
            idx = jdx = 0
            d = min(self.traces[idx][jdx].outs)
            while True:
                trace = self.traces[idx][jdx]
                if d not in trace.outs:
                    (d,) = set(trace.outs) - {-d}

                didx, djdx = D_TO_DIDJ[d]

                idx += didx
                jdx += djdx
                length += 1
                if idx == jdx == 0:
                    break
            if length < self.size:
                raise ImpossibleException
            else:
                return self

    @property
    def cost(self) -> int:
        ret = 0
        for idx, row in enumerate(self.traces):
            for jdx, trace in enumerate(row):
                ret += trace.cost * (1 + idx + jdx * 1000)
        return ret


@aoc2026.expects(8048844179)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        board = Board.from_lines(lines=f.readlines())
    for _ in range(30):
        board = board.with_explicits
    return board.cost


@aoc2026.skip_slow
@aoc2026.expects(8753653269)
def part_two(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        board = Board.from_lines(lines=f.readlines())
    for _ in range(30):
        board = board.with_explicits
    board = board.with_implicits
    return board.cost
