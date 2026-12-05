import itertools
import typing

import aoc2026


def get_operator(button: str) -> typing.Callable[[int], int]:
    if button.startswith("*"):
        return lambda screen: screen * int(button[1:])
    elif button.startswith("/"):
        return lambda screen: screen // int(button[1:])
    elif "->" in button:
        before, _, after = button.partition("->")
        return lambda screen: int(str(screen).replace(before, after))
    elif button == "oct":
        return lambda screen: int(oct(screen)[2:])
    elif button == "bksp":
        return lambda screen: screen // 10
    elif button:
        return lambda screen: screen * 10 + int(button)
    else:
        raise ValueError(button)


@aoc2026.expects(18957)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        operators = [get_operator(button=word[1:-1]) for word in f.readline().split()]

    seen: set[int] = set()
    for operator_set in itertools.product(operators, repeat=3):
        operand = 0
        for operator in operator_set:
            operand = operator(operand)
        seen.add(operand)

    return sum(seen)


@aoc2026.expects(40767683)
def part_two(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        operators = [get_operator(button=word[1:-1]) for word in f.readline().split()]

    seen: set[int] = set()
    stack = [0]
    while stack:
        operand = stack.pop()
        for operator in operators:
            candidate = operator(operand)
            if candidate < 10_000 and candidate not in seen:
                seen.add(candidate)
                stack.append(candidate)

    return sum(seen)
