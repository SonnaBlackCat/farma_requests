"""Залежності сервісу: інтерфейси + прості in-memory реалізації."""
from abc import ABC, abstractmethod
from typing import Dict, List

from .base import Request, Status


class Repository(ABC):
    @abstractmethod
    def add(self, request: Request) -> int: ...
    @abstractmethod
    def get(self, request_id: int) -> "StoredRequest": ...


class StoredRequest:
    def __init__(self, request_id: int, request: Request):
        self.id = request_id
        self.request = request
        self.status = Status.NEW


class InMemoryRepository(Repository):
    def __init__(self):
        self._items: Dict[int, StoredRequest] = {}
        self._next_id = 1

    def add(self, request: Request) -> int:
        rid = self._next_id
        self._next_id += 1
        self._items[rid] = StoredRequest(rid, request)
        return rid

    def get(self, request_id: int) -> StoredRequest:
        return self._items[request_id]


class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> None: ...


class InMemoryNotifier(Notifier):
    def __init__(self):
        self.outbox: List[str] = []

    def send(self, message: str) -> None:
        self.outbox.append(message)


class AuditLog(ABC):
    @abstractmethod
    def record(self, entry: str) -> None: ...


class InMemoryAuditLog(AuditLog):
    def __init__(self):
        self.entries: List[str] = []

    def record(self, entry: str) -> None:
        self.entries.append(entry)
