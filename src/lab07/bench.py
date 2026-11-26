import random
import signal
import timeit
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab07.search import (
    binary_search,
    linear_search,
    two_sum_brute,
    two_sum_fast,
)
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort

HEADER = ("task", "n", "impl", "seconds")
CSV_PATH = Path(__file__).resolve().parents[2] / "data/lab07/bench.csv"
QUADRATIC_SORTS = (bubble_sort, insertion_sort, selection_sort)
TIME_LIMIT = 60
SORT_LO, SORT_HI = -500, 499


class BenchmarkTimeout(Exception):
    """Истекло время, отведённое на один замер."""


def stop_measurement(signum, frame):
    raise BenchmarkTimeout


def measure(operation, number=1, limit=None):
    if limit is None:
        return round(timeit.timeit(operation, number=number) / number, 9)

    previous_handler = signal.signal(signal.SIGALRM, stop_measurement)
    try:
        signal.setitimer(signal.ITIMER_REAL, limit)
        return round(timeit.timeit(operation, number=number) / number, 9)
    except BenchmarkTimeout:
        return f"> {limit}"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous_handler)


def bench_sorts(n):
    data = [random.randint(SORT_LO, SORT_HI) for _ in range(n)]
    rows = []
    for fn in QUADRATIC_SORTS:
        limit = TIME_LIMIT if n == 100_000 else None
        rows.append(("sort", n, fn.__name__, measure(lambda: fn(data), limit=limit)))
    rows.append(("sort", n, "sorted", measure(lambda: sorted(data), number=10)))
    return rows


def bench_search():
    n = 100_000
    data = [random.randrange(n) for _ in range(n)]
    queries = [random.randrange(n) for _ in range(10_000)]
    sort_seconds = measure(lambda: sorted(data), number=10)
    ordered = sorted(data)
    linear_seconds = measure(lambda: [linear_search(data, x) for x in queries])
    binary_seconds = measure(
        lambda: [binary_search(ordered, x) for x in queries], number=5
    )
    return [
        ("search", n, "linear_search", linear_seconds),
        ("search", n, "binary_search", binary_seconds),
        ("search", n, "sorted (подготовка)", sort_seconds),
    ]


def bench_two_sum(n):
    data = [random.randrange(n) for _ in range(n - 2)]
    data.extend(random.randint(n, 2 * n) for _ in range(2))
    target = data[-2] + data[-1]
    return [
        ("two_sum", n, "two_sum_brute", measure(lambda: two_sum_brute(data, target))),
        ("two_sum", n, "two_sum_fast", measure(lambda: two_sum_fast(data, target), number=10)),
    ]


def main() -> None:
    random.seed(42)
    rows = []
    for n in (1_000, 10_000, 100_000):
        rows.extend(bench_sorts(n))
    rows.extend(bench_search())
    for n in (1_000, 10_000):
        rows.extend(bench_two_sum(n))

    write_csv(rows, CSV_PATH, header=HEADER)
    task, size, implementation, seconds = HEADER
    print(f"{task:<9} {size:>7}  {implementation:<22} {seconds:>13}")
    for task, n, implementation, value in rows:
        seconds = f"{value:.9f}" if isinstance(value, float) else value
        print(f"{task:<9} {n:>7}  {implementation:<22} {seconds:>13}")


if __name__ == "__main__":
    main()
