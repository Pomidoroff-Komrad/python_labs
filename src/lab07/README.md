# ЛР7 — Поиск, сортировка и измерение времени

Команды запускаются из корневой папки `python_labs`. Файлы с кодом лежат рядом с этим отчётом.

## Задание A — поиск и Two Sum

### Код [search.py](search.py)

```python
def linear_search(nums, x) -> int:
    for index, value in enumerate(nums):
        if value == x:
            return index
    return -1


def binary_search(sorted_nums, x) -> int:
    """Возвращает индекс любого вхождения x или -1.

    На неотсортированном списке результат не определён.
    """
    lo, hi = 0, len(sorted_nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_nums[mid] < x:
            lo = mid + 1
        elif sorted_nums[mid] > x:
            hi = mid - 1
        else:
            return mid
    return -1


def two_sum_brute(nums, target) -> tuple[int, int] | None:
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return i, j
    return None


def two_sum_fast(nums, target) -> tuple[int, int] | None:
    seen = {}
    for j, value in enumerate(nums):
        i = seen.get(target - value)
        if i is not None:
            return i, j
        seen[value] = j
    return None
```

### Краткое описание

- `linear_search` идёт по списку слева направо. Если значение встречается несколько раз, функция возвращает индекс первого вхождения. В худшем случае требуется O(n) сравнений.
- `binary_search` проверяет средний элемент отсортированного списка и сужает диапазон `[lo, hi]`. При повторах подходит индекс любого вхождения. Время поиска — O(log n). Обе функции возвращают `-1`, если элемента нет.
- `two_sum_brute` перебирает пары индексов за O(n²) в худшем случае. `two_sum_fast` хранит индексы уже просмотренных чисел и проверяет, есть ли среди них `target - value`. Словарь позволяет пройти список за O(n) в среднем, используя O(n) дополнительной памяти.

### Проверочные примеры

```pycon
>>> from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
>>> linear_search([4, 2, 7, 2], 2)
1
>>> binary_search([1, 3, 5, 7], 5)
2
>>> binary_search([], 5)
-1
>>> two_sum_brute([2, 7, 11, 15], 9)
(0, 1)
>>> two_sum_fast([3, 3], 6)
(0, 1)
```

## Задание B — сортировки

### Код [sorting.py](sorting.py)

```python
def bubble_sort(nums) -> list:
    result = list(nums)
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if result[i] > result[i + 1]:
                result[i], result[i + 1] = result[i + 1], result[i]
                swapped = True
        if swapped == False:
            break
    return result


def insertion_sort(nums) -> list:
    result = list(nums)
    for i in range(len(result)):
        for j in range(i, 0, -1):
            if result[j] < result[j-1]:
                result[j], result[j-1] = result[j-1], result[j]
    return result


def selection_sort(nums) -> list:
    result = list(nums)
    for i in range(len(result)):
        smallest = i
        for j in range(i + 1, len(result)):
            if result[j] < result[smallest]:
                smallest = j
        if smallest != i:
            result[i], result[smallest] = result[smallest], result[i]
    return result
```

### Краткое описание

В пузырьковой сортировке сравниваю соседние элементы. После прохода наибольший элемент необработанной части стоит справа. Если флаг `swapped` остался ложным, цикл заканчивается. На отсортированном списке из 50 элементов достаточно 49 сравнений.

Во вставках очередной элемент перемещается влево соседними обменами. Сортировка выбором ищет минимум в оставшейся части списка и ставит его на очередное место. Все три функции работают с копией списка и имеют сложность O(n²) в худшем случае.

### Проверочный список

```pycon
>>> from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort
>>> nums = [3, -1, 3, 0]
>>> [fn(nums) for fn in (bubble_sort, insertion_sort, selection_sort)]
[[-1, 0, 3, 3], [-1, 0, 3, 3], [-1, 0, 3, 3]]
>>> nums
[3, -1, 3, 0]
```

## Задание C — проверка против эталона

### Проверка сортировки в [check.py](check.py)

```python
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
```

`check_sorting` сравнивает результат с `sorted` и проверяет, что функция вернула новый список и сохранила исходный. Для поиска эталон — `list.index`. Если на отсортированном списке есть дубликаты, для бинарного поиска подходит любой индекс с нужным значением. В Two Sum проверяю наличие решения, порядок индексов и сумму пары.

### Запуск

```bash
python -m src.lab07.check
```

### Вывод

```text
OK: 507 проверок
```

Из них 300 сценариев для сортировок, 107 для поиска и 100 для Two Sum.

![Вывод check.py](../../images/lab07/check.png)

## Задание D — бенчмарк

### Замер времени в [bench.py](bench.py)

```python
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
```

Данные генерируются с `random.seed(42)` до начала замеров. Для каждого размера все сортировки получают одинаковый список. В поиске замеряется серия из 10 000 запросов к списку из 100 000 элементов, а подготовка отсортированного списка вынесена в свою строку. В Two Sum ответ существует: последние два элемента дают нужную сумму.

Для быстрых операций `timeit` суммирует время нескольких запусков, после чего я делю его на число запусков. Запись `> 60` означает, что замер остановился по таймеру. Результаты сохраняются в [bench.csv](../../data/lab07/bench.csv) через `write_csv` из ЛР4.

### Запуск

```bash
python -m src.lab07.bench
```

### Результаты

| task | n | impl | seconds |
|---|---:|---|---:|
| sort | 1000 | `bubble_sort` | 0.024063531 |
| sort | 1000 | `insertion_sort` | 0.025953187 |
| sort | 1000 | `selection_sort` | 0.015284616 |
| sort | 1000 | `sorted` | 5.8895e-05 |
| sort | 10000 | `bubble_sort` | 3.259635743 |
| sort | 10000 | `insertion_sort` | 2.917986308 |
| sort | 10000 | `selection_sort` | 1.235995728 |
| sort | 10000 | `sorted` | 0.000880653 |
| sort | 100000 | `bubble_sort` | &gt; 60 |
| sort | 100000 | `insertion_sort` | &gt; 60 |
| sort | 100000 | `selection_sort` | &gt; 60 |
| sort | 100000 | `sorted` | 0.013500233 |
| search | 100000 | `linear_search` | 18.170396838 |
| search | 100000 | `binary_search` | 0.016863198 |
| search | 100000 | `sorted (подготовка)` | 0.016480889 |
| two_sum | 1000 | `two_sum_brute` | 0.020626762 |
| two_sum | 1000 | `two_sum_fast` | 0.000118096 |
| two_sum | 10000 | `two_sum_brute` | 1.825847359 |
| two_sum | 10000 | `two_sum_fast` | 0.001263569 |

![Вывод bench.py](../../images/lab07/bench.png)

## Выводы

При увеличении списка в десять раз пузырёк делает примерно в сто раз больше сравнений, поскольку число проходов и длина прохода растут вместе с размером списка. В замере от 1 000 до 10 000 элементов время выросло в 135,5 раза. Для `sorted` оценка O(n log n) даёт рост примерно в 12–13 раз на тех же размерах. В замере получилось 15,0 раза.

Сравнение с серединой позволяет отбросить половину списка только при известном порядке элементов. Для 10 000 запросов линейный поиск занял 18,170 с, бинарный — 0,017 с, сортировка перед поиском — 0,016 с. По среднему времени на запрос в этом замере подготовка окупилась бы примерно с десятого запроса к одному списку. Первый прогон `check.py` выявил выход за границы на пустом списке. Я задал последний допустимый индекс как `len(sorted_nums) - 1` и при переходе влево исключил уже проверенный `mid`. После исправления прошли все 507 сценариев.
