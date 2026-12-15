"""Compare linear list lookup, binary search, and set lookup timings."""

import random
import time

from algorithms import binary_search


# AI-assisted (Copilot); run this locally and compare the growth pattern.
def time_lookups(items, targets, lookup):
    start = time.perf_counter()
    for target in targets:
        lookup(items, target)
    return time.perf_counter() - start


# AI-assisted (Copilot); run this locally and compare the growth pattern.
def main():
    sizes = (1_000, 10_000, 100_000, 1_000_000)
    print("{:>10} {:>15} {:>15} {:>15}".format(
        "n", "list (s)", "binary (s)", "set (s)"
    ))

    for size in sizes:
        items = list(range(size))
        targets = [random.randrange(size) for _ in range(500)]
        items_set = set(items)

        list_seconds = time_lookups(items, targets, lambda values, target: target in values)
        binary_seconds = time_lookups(
            items, targets, lambda values, target: binary_search(values, target) != -1
        )
        set_seconds = time_lookups(items_set, targets, lambda values, target: target in values)

        print("{:>10} {:>15.6f} {:>15.6f} {:>15.6f}".format(
            size, list_seconds, binary_seconds, set_seconds
        ))


if __name__ == "__main__":
    main()
