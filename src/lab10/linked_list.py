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
