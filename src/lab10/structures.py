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
