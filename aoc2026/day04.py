import itertools

import aoc2026


def get_match_length(barcode: str) -> int:
    for length in range(1, len(barcode) + 1):
        segments = itertools.batched(barcode, n=length, strict=False)
        if all(
            all(
                left == right or left == "?" or right == "?"
                for left, right in zip(lefts, rights, strict=False)
            )
            for lefts, rights in itertools.combinations(segments, r=2)
        ):
            return length
    raise ValueError(barcode)


@aoc2026.expects(7984)
def part_one(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        return sum(get_match_length(barcode=line.strip()) for line in f)


@aoc2026.expects(1999)
def part_two(path_to_input: str) -> int:
    with open(file=path_to_input) as f:
        return get_match_length(barcode="".join(line.strip() for line in f))
