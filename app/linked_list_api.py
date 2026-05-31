from __future__ import annotations
from tkinter import messagebox
from dataclasses import dataclass
from enum import Enum
from types import SimpleNamespace
from typing import List, Optional



class Backend(str, Enum):
    CPP_DYN = "cpp_dyn"
    CPP_STL = "cpp_stl"
    PYTHON = "python"


class ListError(RuntimeError):
    pass


@dataclass
class LinkedListHandle:
    # backend: какой вариант выбран (Python / C++ dyn / C++ STL)
    # impl: объект реализации, который реально хранит список и умеет выполнять методы
    backend: Backend
    impl: object


class SinglyLinkedListPy:
    # внутренний узел списка: value + ссылка на следующий узел.
    # узлы создаются динамически (в Python — это обычные объекты).
    class _Node:
        __slots__ = ("value", "next")

        def __init__(self, value: int, next: Optional["SinglyLinkedListPy._Node"] = None) -> None:
            self.value = value
            self.next = next

    def __init__(self) -> None:
        # head — первый узел, tail — последний узел (чтобы push_back был O(1))
        # size — чтобы быстро отдавать размер без обхода.
        self._head: Optional[SinglyLinkedListPy._Node] = None
        self._tail: Optional[SinglyLinkedListPy._Node] = None
        self._size = 0

    def clear(self) -> None:
        if messagebox.askyesno("Очистить список", "Вы уверены, что хотите очистить список?"):
            self._head = None
            self._tail = None
            self._size = 0




    def size(self) -> int:
        return self._size

    def push_front(self, value: int) -> None:
        # новый узел становится головой, а его next указывает на старую голову.
        n = self._Node(value, self._head)
        self._head = n
        if self._tail is None:
            self._tail = n
        self._size += 1

    def push_back(self, value: int) -> None:
        # добавление в конец:
        # - если список пустой: head=tail=новый узел
        # - иначе: tail.next=новый узел и tail=новый узел
        n = self._Node(value, None)
        if self._tail is None:
            self._head = self._tail = n
        else:
            self._tail.next = n
            self._tail = n
        self._size += 1

    def pop_front(self) -> int:
        # Удаление первого элемента: head = head.next
        if self._head is None:
            raise RuntimeError("Нельзя выполнить pop_front: список пуст")

        v = self._head.value
        self._head = self._head.next
        self._size -= 1
        if self._head is None:
            self._tail = None
        return v

    def pop_back(self) -> int:
        # удаление последнего элемента:
        # - если один элемент, это частный случай
        # - иначе надо дойти до узла "перед tail", чтобы отцепить последний
        if self._head is None:
            raise RuntimeError("Нельзя выполнить pop_back: список пуст")

        if self._head is self._tail:
            v = self._head.value
            self.clear()
            return v

        # Идём до узла перед tail.
        prev = self._head
        while prev.next is not self._tail:
            assert prev.next is not None
            prev = prev.next

        assert self._tail is not None
        v = self._tail.value
        prev.next = None
        self._tail = prev
        self._size -= 1
        return v

    def get_at(self, index: int) -> int:
        # достаём значение по индексу (0..size-1).
        # в односвязном списке доступ по индексу — O(n), нужно пройти от головы.
        if index < 0 or index >= self._size:
            raise RuntimeError("Неверный индекс: вне диапазона")

        cur = self._head
        for _ in range(index):
            assert cur is not None
            cur = cur.next
        assert cur is not None
        return cur.value

    def insert_at(self, index: int, value: int) -> None:
        # вставка по индексу:
        # - index == 0 -> push_front
        # - index == size -> push_back
        # - иначе нужно найти узел "перед позицией вставки" и вклинить новый узел.
        if index < 0 or index > self._size:
            raise RuntimeError("Неверный индекс вставки: допустимо 0..size")
        if index == 0:
            self.push_front(value)
            return
        if index == self._size:
            self.push_back(value)
            return

        prev = self._head
        for _ in range(index - 1):
            assert prev is not None
            prev = prev.next
        assert prev is not None
        prev.next = self._Node(value, prev.next)
        self._size += 1

    def remove_at(self, index: int) -> int:
        # удаление по индексу:
        # - index == 0 -> pop_front
        # - index == size-1 -> pop_back
        # - иначе находим узел "перед удаляемым" и перескакиваем через удаляемый.
        if index < 0 or index >= self._size:
            raise RuntimeError("Неверный индекс удаления: вне диапазона")
        if index == 0:
            return self.pop_front()
        if index == self._size - 1:
            return self.pop_back()

        prev = self._head
        for _ in range(index - 1):
            assert prev is not None
            prev = prev.next
        assert prev is not None and prev.next is not None

        target = prev.next
        v = target.value
        prev.next = target.next
        self._size -= 1
        return v

    def find_first(self, value: int) -> int:
        # поиск первого вхождения значения.
        # возвращаем индекс или -1 
        idx = 0
        cur = self._head
        while cur is not None:
            if cur.value == value:
                return idx
            cur = cur.next
            idx += 1
        return -1

    def to_list(self) -> List[int]:
        
        out: List[int] = []
        cur = self._head
        while cur is not None:
            out.append(cur.value)
            cur = cur.next
        return out


def _load_backend(backend: Backend):
   
    if backend == Backend.CPP_DYN:
        import sll_dyn as m  

        return m
    if backend == Backend.CPP_STL:
        import sll_stl as m  

        return m
    if backend == Backend.PYTHON:
  
        return SimpleNamespace(SinglyLinkedList=SinglyLinkedListPy)
    raise ValueError(f"Unknown backend: {backend}")


def create(backend: Backend) -> LinkedListHandle:
    # Создаём новый пустой список выбранного типа.
    m = _load_backend(backend)
    return LinkedListHandle(backend=backend, impl=m.SinglyLinkedList())


def size(h: LinkedListHandle) -> int:
    return int(h.impl.size())


def to_list(h: LinkedListHandle) -> List[int]:
    return list(h.impl.to_list())


def clear(h: LinkedListHandle) -> None:
    h.impl.clear()


def push_front(h: LinkedListHandle, value: int) -> None:
    h.impl.push_front(int(value))


def push_back(h: LinkedListHandle, value: int) -> None:
    h.impl.push_back(int(value))


def pop_front(h: LinkedListHandle) -> int:

    try:
        return int(h.impl.pop_front())
    except Exception as e:  # noqa: BLE001
        raise ListError(str(e)) from e


def pop_back(h: LinkedListHandle) -> int:
    try:
        return int(h.impl.pop_back())
    except Exception as e:  # noqa: BLE001
        raise ListError(str(e)) from e


def insert_at(h: LinkedListHandle, index: int, value: int) -> None:
    try:
        h.impl.insert_at(int(index), int(value))
    except Exception as e:  # noqa: BLE001
        raise ListError(str(e)) from e


def remove_at(h: LinkedListHandle, index: int) -> int:
    try:
        return int(h.impl.remove_at(int(index)))
    except Exception as e:  # noqa: BLE001
        raise ListError(str(e)) from e


def get_at(h: LinkedListHandle, index: int) -> int:
    try:
        return int(h.impl.get_at(int(index)))
    except Exception as e:  # noqa: BLE001
        raise ListError(str(e)) from e


def find_first(h: LinkedListHandle, value: int) -> Optional[int]:
    # Внутри backend возвращает индекс или -1.
    # Для GUI удобнее: либо индекс (int), либо None (не найдено).
    idx = int(h.impl.find_first(int(value)))
    return None if idx < 0 else idx

