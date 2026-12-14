"""Task 1 - time 500 look-ups three ways: x in list, binary_search and x in set."""
import random
import time

from algorithms import binary_search

SIZES = [1_000, 10_000, 100_000, 1_000_000]
LOOKUPS = 500


# AI-assisted (Claude), checked by me
def time_lookups(search, targets):
    """Return the seconds taken to call search(x) for every x in targets."""
    start = time.perf_counter()
    for target in targets:
        search(target)
    return time.perf_counter() - start


# AI-assisted (Claude), checked by me
def main():
    """Print one timing row per list size."""
    random.seed(42)                                  # same targets every run
    print(f"{'n':>10} | {'x in list (s)':>14} | {'binary_search (s)':>17} | {'x in set (s)':>13}")
    print("-" * 64)
    for n in SIZES:
        numbers = list(range(n))                     # already sorted, no repeats
        number_set = set(numbers)                    # built once, outside the timing
        # about half the targets exist, half do not (n + x is never in the list)
        targets = [random.randrange(n) if i % 2 == 0 else n + i for i in range(LOOKUPS)]

        list_time = time_lookups(lambda x: x in numbers, targets)
        binary_time = time_lookups(lambda x: binary_search(numbers, x), targets)
        set_time = time_lookups(lambda x: x in number_set, targets)
        print(f"{n:>10,} | {list_time:>14.6f} | {binary_time:>17.6f} | {set_time:>13.6f}")


if __name__ == "__main__":
    main()
