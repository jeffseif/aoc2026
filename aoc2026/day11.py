import dataclasses
import operator
import typing

import aoc2026


@dataclasses.dataclass
class Instruction:
    addend: int
    coefficient: int
    predicate: typing.Callable[[int], bool]

    @classmethod
    def from_line(cls, line: str) -> typing.Self:
        _, _, rhs = line.partition(" = ")
        operation, _, conditional = rhs.partition(" if acc ")
        if conditional:
            cmp_str, threshold = conditional.split()
            cmp = operator.lt if cmp_str == "<" else operator.gt

            def predicate(acc: int) -> bool:
                return cmp(acc, int(threshold))
        else:
            predicate = lambda acc: True

        left, op, right = operation.split()
        if left == "acc":
            addend = int(right) * (-1 if op == "-" else 1)
            coefficient = +1
        else:
            addend = int(left)
            coefficient = +1 if op == "+" else -1

        return cls(addend=addend, coefficient=coefficient, predicate=predicate)

    def __call__(self, acc: int) -> int:
        return acc * self.coefficient + self.addend if self.predicate(acc) else acc


@aoc2026.expects(3581454849140)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        instructions = list(map(Instruction.from_line, f))
    value = 2026
    for instruction in instructions:
        value = instruction(value)
    return value


@aoc2026.expects(0)
def part_two(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        instructions = list(map(Instruction.from_line, f))
    for start in range(-10_000_000, +10_000_000):
        value = start
        for instruction in instructions:
            value = instruction(value)
        if value == 2026:
            print(start)

    return 0
