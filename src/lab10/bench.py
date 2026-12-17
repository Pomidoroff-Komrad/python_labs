import timeit
from collections import deque

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n: int) -> tuple[float, float]:
    lst = list(range(n))
    dq = deque(range(n))
    t_list = timeit.timeit(lambda: lst.pop(0), number=n)
    t_deque = timeit.timeit(lambda: dq.popleft(), number=n)
    return t_list, t_deque


def bench_prepend(n: int) -> tuple[float, float]:
    lst = []
    head = None

    def prepend():
        nonlocal head
        head = ll_prepend(head, 1)

    t_list = timeit.timeit(lambda: lst.insert(0, 1), number=n)
    t_ll = timeit.timeit(prepend, number=n)
    return t_list, t_ll


def main() -> None:
    header = ("Операция", "n", "list (с)", "deque/ll (с)", "Ускорение")
    fmt = "{:<18} {:>7} {:>12} {:>14} {:>11}"
    print(fmt.format(*header))
    rows = []
    for name, bench in [("Очередь", bench_queue), ("Вставка в начало", bench_prepend)]:
        for n in (10_000, 100_000):
            t_list, t_other = bench(n)
            row = (name, n, f"{t_list:.8f}", f"{t_other:.8f}", f"{t_list / t_other:.2f}")
            print(fmt.format(*row))
            rows.append(row)
    write_csv(rows, "data/lab10/bench.csv", header=header)


if __name__ == "__main__":
    main()
