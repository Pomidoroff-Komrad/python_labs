import random

from src.lab07.search import (
    binary_search,
    linear_search,
    two_sum_brute,
    two_sum_fast,
)
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort

TRIALS = 100
SEARCH_CASES = (
    ([], 1),
    ([5], 5),
    ([5], 4),
    ([3, 1], 1),
    ([3, 1], 3),
    ([3, 1], 2),
    ([4, 2, 7, 2], 2),
)


def random_list():
    return [random.randint(-100, 100) for _ in range(random.randint(0, 50))]


def check_sorting(fn, trials=TRIALS) -> None:
    edge_cases = ([], [-1], [3, -2, 3, -2])
    name = fn.__name__
    for trial in range(trials):
        nums = list(edge_cases[trial]) if trial < len(edge_cases) else random_list()
        original = nums.copy()
        expected = sorted(nums)
        result = fn(nums)
        assert result == expected, f"{name} на {original}: {result}, ожидалось {expected}"
        assert nums == original, f"{name} изменила {original}: {nums}"
        assert result is not nums, f"{name} вернула исходный список {original}"


def expected_index(nums, x):
    try:
        return nums.index(x)
    except ValueError:
        return -1


def check_search_case(nums, x):
    expected = expected_index(nums, x)
    actual = linear_search(nums, x)
    assert actual == expected, f"linear_search({nums}, {x}): {actual}, ожидалось {expected}"

    ordered = sorted(nums)
    expected = expected_index(ordered, x)
    actual = binary_search(ordered, x)
    if expected == -1:
        correct = actual == -1
    else:
        correct = 0 <= actual < len(ordered) and ordered[actual] == x
    assert correct, f"binary_search({ordered}, {x}): {actual}, list.index -> {expected}"


def check_search() -> None:
    for nums, x in SEARCH_CASES:
        check_search_case(nums, x)
    for _ in range(TRIALS):
        nums = random_list()
        x = random.choice(nums) if nums and random.randrange(2) else random.randint(-120, 120)
        check_search_case(nums, x)


def check_two_sum(trials=TRIALS) -> None:
    edge_cases = (([], 0), ([1], 2), ([2, 2], 4), ([1, 2, 3, 4], 5))
    for trial in range(trials):
        if trial < len(edge_cases):
            nums, target = edge_cases[trial]
        else:
            nums = random_list()
            if len(nums) >= 2 and trial % 2 == 0:
                i, j = random.sample(range(len(nums)), 2)
                target = nums[i] + nums[j]
            else:
                target = random.randint(-250, 250)

        brute = two_sum_brute(nums, target)
        fast = two_sum_fast(nums, target)
        case = f"nums={nums}, target={target}, brute={brute}, fast={fast}"
        assert (brute is None) == (fast is None), case
        for pair in (brute, fast):
            if pair is not None:
                i, j = pair
                assert 0 <= i < j < len(nums) and nums[i] + nums[j] == target, case


def main() -> None:
    random.seed(42)
    sorts = (bubble_sort, insertion_sort, selection_sort)
    for fn in sorts:
        check_sorting(fn)
    check_search()
    check_two_sum()
    total = len(sorts) * TRIALS + len(SEARCH_CASES) + 2 * TRIALS
    print(f"OK: {total} проверок")


if __name__ == "__main__":
    main()
