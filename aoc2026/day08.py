import functools
import math

import aoc2026


@aoc2026.expects("hfdwnrcnqcdwnqhf")
def part_one(path_to_input: str) -> str:
    with open(file=path_to_input) as f:
        _, seed = f.readline().split()
        _, _, start_str = f.readline().split()
        _, _, length_str = f.readline().split()
    start = int(start_str)
    length = int(length_str)

    password = seed
    n = 1
    while len(password) < start + length:
        password += "".join(reversed(password[n - 1 : 2 * n - 1]))
        n += 1
    return password[start - 1 : start + length - 1]


@functools.cache
def get_jdx(idx: int, seed: str) -> int:
    group = math.floor(((8 * idx + 1) ** 0.5 - 1) / 2)
    jdx = group * (group + 5) // 2 - idx
    # print(idx + len(seed), group, jdx)
    if jdx >= len(seed):
        return get_jdx(idx=jdx - len(seed), seed=seed)
    else:
        return jdx


@aoc2026.expects("rchfddcqnrchfnwd")
def part_two(path_to_input: str) -> str:
    with open(file=path_to_input) as f:
        _, seed = f.readline().split()
        _, _, start_str = f.readline().split()
        _, _, length_str = f.readline().split()
    start = int(start_str) + 100_000_000_000_000
    length = int(length_str)

    return "".join(
        seed[get_jdx(idx=idx, seed=seed)]
        for idx in range(start - len(seed) - 1, start - len(seed) - 1 + length)
    )
