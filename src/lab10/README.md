# ЛР10 — Стек, очередь, связные списки и бенчмарки

## Задание A — стек и очередь

### Код [structures.py](structures.py)

```python
from collections import deque
from operator import add, mul, sub, truediv
from typing import Any


def stack_push(st: list, item: Any) -> None:
    st.append(item)


def stack_pop(st: list) -> Any:
    if stack_is_empty(st):
        raise IndexError("Нельзя снять элемент с пустого стека")
    return st.pop()

def stack_peek(st: list) -> Any:
    if st:
        return st[-1]
    else:
        return None


def stack_is_empty(st: list) -> bool:
    return not st


def queue_enqueue(q: deque, item: Any) -> None:
    q.append(item)


def queue_dequeue(q: deque) -> Any:
    if queue_is_empty(q):
        raise IndexError("Нельзя извлечь элемент из пустой очереди")
    return q.popleft()


def queue_peek(q: deque) -> Any:
    return q[0] if q else None


def queue_is_empty(q: deque) -> bool:
    return not q


def is_balanced(s: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    for char in s:
        if char in pairs.values():
            stack_push(st, char)
        elif char in pairs:
            if stack_is_empty(st) or stack_pop(st) != pairs[char]:
                return False
    return stack_is_empty(st)
```

### Краткое описание

Стек работает по принципу LIFO. Последним добавили 20, первым извлечём 20.
Для стека используется обычный список. Вершина стека находится в конце списка.

Очередь работает по принципу FIFO. Первым добавили 10, первым извлечём 10.
Для очереди используется `deque` из модуля `collections`. Элементы добавляются
справа и извлекаются слева.

| Действие | Стек | Очередь |
| --- | --- | --- |
| Добавление | `stack_push` | `queue_enqueue` |
| Извлечение | `stack_pop` | `queue_dequeue` |
| Просмотр без удаления | `stack_peek` | `queue_peek` |
| Проверка на пустоту | `stack_is_empty` | `queue_is_empty` |

Все операции в таблице занимают O(1). Для добавления и удаления в конце
`list` это амортизированная оценка, так как иногда нужно менять размер
выделенной памяти. При просмотре пустого стека или очереди функция возвращает
`None`, при попытке извлечь элемент возникает `IndexError`.

`is_balanced` за один проход по строке проверяет скобки `()`, `[]` и `{}`.
Открывающие скобки добавляются в стек. Каждая закрывающая скобка должна
соответствовать последней открытой. Остальные символы пропускаются.
Если все пары совпали и стек в конце пуст, функция возвращает `True`.
Время работы O(n), дополнительная память в худшем случае O(n).

### Проверочные примеры

Команды выполняются из корня проекта. Ключ `-i` оставляет интерпретатор
открытым после запуска модуля.

```bash
python3 -i -m src.lab10.structures
```

#### 1. Стек и очередь

```pycon
>>> st = []
>>> stack_push(st, 10)
>>> stack_push(st, 20)
>>> stack_peek(st), stack_pop(st), st
(20, 20, [10])
>>> stack_is_empty(st)
False
>>> q = deque()
>>> queue_enqueue(q, 10)
>>> queue_enqueue(q, 20)
>>> queue_peek(q), queue_dequeue(q), q
(10, 10, deque([20]))
>>> queue_is_empty(q)
False
```

#### 2. Проверка скобок

```pycon
>>> is_balanced("a[2] + (b)"), is_balanced("([)]")
(True, False)
>>> is_balanced("(("), is_balanced("")
(False, True)
```

### Вывод

![Вывод structures.py](../../images/lab10/structures.png)

## Задание B — односвязный список

### Код [linked_list.py](linked_list.py)

```python
from __future__ import annotations


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def ll_from_list(values: list) -> Node | None:
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head) -> list:
    values = []
    while head is not None:
        values.append(head.value)
        head = head.next
    return values


def ll_length(head) -> int:
    length = 0
    while head is not None:
        length += 1
        head = head.next
    return length


def ll_prepend(head, value) -> Node:
    return Node(value, head)


def ll_append(head, value) -> Node:
    if head is None:
        return Node(value)
    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = Node(value)
    return head


def ll_insert(head, idx: int, value) -> Node:
    if idx < 0:
        raise IndexError("Индекс не может быть отрицательным")
    if idx == 0:
        return ll_prepend(head, value)

    prev = head
    for _ in range(idx - 1):
        if prev is None:
            raise IndexError("Индекс больше длины списка")
        prev = prev.next
    if prev is None:
        raise IndexError("Индекс больше длины списка")
    prev.next = Node(value, prev.next)
    return head


def ll_remove(head, value) -> Node | None:
    """Удалить первое вхождение значения."""
    prev = None
    cur = head
    while cur is not None:
        if cur.value == value:
            if prev is None:
                return cur.next
            prev.next = cur.next
            return head
        prev, cur = cur, cur.next
    raise ValueError("Значение не найдено в списке")


def ll_reverse(head) -> Node | None:
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head) -> str:
    parts = [f"[{value}]" for value in ll_to_list(head)]
    parts.append("None")
    return " -> ".join(parts)
```

### Краткое описание

Узел `Node` хранит значение `value` и ссылку `next` на следующий узел.
У последнего узла `next` равен `None`. Переменная `head` указывает на первый
узел списка. Для пустого списка `head` равен `None`. При вставке, удалении
и развороте первый узел может поменяться, поэтому результат записывается
обратно в `head`.

| Функция | Действие | Время в худшем случае |
| --- | --- | --- |
| `ll_from_list` | Обходит исходный список с конца и добавляет узлы в начало | O(n) |
| `ll_to_list` | Собирает значения по порядку в обычный список | O(n) |
| `ll_length` | Считает узлы от головы до конца | O(n) |
| `ll_prepend` | Создаёт новую голову со ссылкой на старую | O(1) |
| `ll_append` | Находит хвост и присоединяет новый узел | O(n) |
| `ll_insert` | Вставляет узел по индексу от 0 до n включительно | O(n) |
| `ll_remove` | Удаляет первое вхождение значения | O(n) |
| `ll_reverse` | Меняет направление ссылок на месте | O(n) |
| `ll_repr` | Возвращает цепочку значений со стрелками | O(n) при постоянной длине значений |

Чтобы вставить узел в середину, нужно пройти от головы до его предшественника.
Само изменение ссылок занимает O(1). Недопустимый индекс вызывает `IndexError`,
отсутствующее значение при удалении вызывает `ValueError`.

При развороте сохраняем следующий узел в `nxt`, направляем `cur.next` на
предыдущий узел `prev` и переходим к сохранённому узлу. Так не теряется
необработанная часть цепочки. Дополнительная память O(1).

### Проверочные примеры

```bash
python3 -i -m src.lab10.linked_list
```

#### 1. Добавление и удаление элементов

```pycon
>>> head = ll_from_list([2, 4])
>>> head = ll_prepend(head, 1)
>>> head = ll_append(head, 5)
>>> head = ll_insert(head, 2, 3)
>>> ll_to_list(head)
[1, 2, 3, 4, 5]
>>> head = ll_remove(head, 4)
>>> ll_length(head), ll_to_list(head)
(4, [1, 2, 3, 5])
```

#### 2. Разворот списка

```pycon
>>> head = ll_from_list([1, 2, 3])
>>> print(ll_repr(head))
[1] -> [2] -> [3] -> None
>>> head = ll_reverse(head)
>>> print(ll_repr(head))
[3] -> [2] -> [1] -> None
```

### Вывод

![Вывод linked_list.py до и после разворота](../../images/lab10/linked_list.png)

## Задание C — бенчмарк

### Код [bench.py](bench.py)

```python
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
```

### Краткое описание

В `bench_queue` список и очередь заполняются до начала замера. Затем из каждой
структуры по очереди извлекаются все n элементов. В `bench_prepend` обе
структуры изначально пусты, в начало каждой добавляется n элементов.

`timeit` измеряет суммарное время n операций в секундах. Для расчёта ускорения
время работы с `list` делится на время работы с `deque` или связным списком.
Результаты сохраняются в [bench.csv](../../data/lab10/bench.csv) через
[write_csv из ЛР4](../lab04/io_txt_csv.py).

### Запуск

```bash
python3 -m src.lab10.bench
```

### Результаты

| Операция | n | list, с | deque или связный список, с | Ускорение |
| --- | ---: | ---: | ---: | ---: |
| Извлечение из очереди | 10 000 | 0.00435967 | 0.00041083 | 10.61× |
| Извлечение из очереди | 100 000 | 0.56478529 | 0.00401054 | 140.83× |
| Вставка в начало | 10 000 | 0.01183004 | 0.00152671 | 7.75× |
| Вставка в начало | 100 000 | 1.13897058 | 0.01497279 | 76.07× |

![Вывод bench.py](../../images/lab10/bench.png)

## Выводы

После `list.pop(0)` все оставшиеся элементы сдвигаются на одну позицию.
За n извлечений получается (n − 1) + (n − 2) + … + 1 сдвигов, поэтому
опустошение списка занимает O(n²). У `deque.popleft()` одно извлечение
занимает O(1), а вся серия — O(n). На 100 000 элементах очередь на `deque`
оказалась быстрее в 140,83 раза.

При каждой вставке через `list.insert(0, x)` приходится сдвигать вправо все
ранее добавленные элементы. За n вставок получается O(n²). В `ll_prepend`
достаточно создать один узел и сохранить в нём ссылку на прежнюю голову.
Одна вставка занимает O(1), вся серия — O(n). При увеличении числа вставок
с 10 000 до 100 000 общее время выросло в 9,8 раза, а среднее время одной
вставки в связный список осталось около 0,15 мкс.

## Дополнительное задание

### Код [structures.py](structures.py)

```python
def rpn(expr: str) -> float:
    """Вычислить выражение в обратной польской записи."""
    operations = {"+": add, "-": sub, "*": mul, "/": truediv}
    st = []
    for token in expr.split():
        if token in operations:
            if len(st) < 2:
                raise ValueError("Для операции нужны два числа")
            right = stack_pop(st)
            left = stack_pop(st)
            stack_push(st, operations[token](left, right))
        else:
            stack_push(st, float(token))
    if len(st) != 1:
        raise ValueError("В стеке должен остаться один результат")
    return stack_pop(st)
```

### Код [linked_list.py](linked_list.py)

```python
def ll_middle(head) -> Node | None:
    """При чётной длине вернуть правый из двух средних узлов."""
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def ll_has_cycle(head) -> bool:
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


class DoublyNode:
    def __init__(self, value, prev=None, next=None):
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values: list) -> DoublyNode | None:
    head = None
    for value in reversed(values):
        node = DoublyNode(value, next=head)
        if head is not None:
            head.prev = node
        head = node
    return head


def dll_append(head, value) -> DoublyNode:
    if head is None:
        return DoublyNode(value)
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = DoublyNode(value, prev=tail)
    return head


def dll_repr(head) -> str:
    if head is None:
        return "None"
    parts = []
    while head is not None:
        parts.append(f"[{head.value}]")
        head = head.next
    return "None <- " + " <-> ".join(parts) + " -> None"
```

### Краткое описание

`rpn` вычисляет выражение в обратной польской записи. Числа добавляются
в стек. При встрече знака операции из стека извлекается сначала правый
операнд, затем левый. Результат возвращается в стек. В конце должно
остаться одно число.

`ll_middle` находит середину списка за один проход. Медленный указатель
проходит один узел за шаг, быстрый — два. Когда быстрый доходит до конца,
медленный оказывается в середине. Для чётной длины берётся правый из двух
средних узлов, для пустого списка возвращается `None`.

`ll_has_cycle` проверяет наличие цикла по алгоритму Флойда. Если есть цикл,
быстрый указатель догонит медленный. Узлы сравниваются через `is`, так как
у разных узлов могут совпадать значения. Поиск середины и проверка цикла
занимают O(n) времени и O(1) дополнительной памяти.

В двусвязном списке у узла `DoublyNode` есть ссылка `prev` на предыдущий узел.
`dll_from_list` создаёт список за O(n), `dll_append` за O(n) находит последний
узел и связывает его с новым в обе стороны. `dll_repr` выводит связи между узлами.

### Проверочные примеры

#### 1. Обратная польская запись

```pycon
>>> from src.lab10.structures import rpn
>>> rpn("3 4 + 2 *")
14.0
>>> rpn("8 2 /")
4.0
```

#### 2. Середина списка и проверка цикла

```pycon
>>> from src.lab10.linked_list import ll_from_list, ll_middle, ll_has_cycle
>>> head = ll_from_list([1, 2, 3])
>>> ll_middle(head).value, ll_has_cycle(head)
(2, False)
>>> head.next.next.next = head
>>> ll_has_cycle(head)
True
>>> head.next.next.next = None
```

#### 3. Двусвязный список

```pycon
>>> from src.lab10.linked_list import dll_from_list, dll_append, dll_repr
>>> d = dll_from_list(["A", "B"])
>>> d = dll_append(d, "C")
>>> d.next.prev is d
True
>>> print(dll_repr(d))
None <- [A] <-> [B] <-> [C] -> None
```
