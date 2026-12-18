"""Адаптери, що дають обом реалізаціям однаковий інтерфейс для тестів поведінки."""
import pytest

from farma_requests.naive import RequestManager
from farma_requests.refactored import (InMemoryAuditLog, InMemoryNotifier,
                                       InMemoryRepository, RequestService,
                                       create_request)


class NaiveAdapter:
    def __init__(self):
        self._m = RequestManager()

    def create(self, code, data):
        return self._m.create(code, data)

    def approve(self, rid):
        self._m.approve(rid)

    def reject(self, rid, reason):
        self._m.reject(rid, reason)

    def summary(self, rid):
        return self._m.summary(rid)

    @property
    def outbox(self):
        return self._m.outbox

    @property
    def log(self):
        return self._m.log


class RefactoredAdapter:
    def __init__(self):
        self._notifier = InMemoryNotifier()
        self._audit = InMemoryAuditLog()
        self._svc = RequestService(InMemoryRepository(), self._notifier, self._audit)

    def create(self, code, data):
        return self._svc.submit(create_request(code, data))

    def approve(self, rid):
        self._svc.approve(rid)

    def reject(self, rid, reason):
        self._svc.reject(rid, reason)

    def summary(self, rid):
        return self._svc.summary(rid)

    @property
    def outbox(self):
        return self._notifier.outbox

    @property
    def log(self):
        return self._audit.entries


@pytest.fixture(params=[NaiveAdapter, RefactoredAdapter], ids=["naive", "refactored"])
def impl(request):
    return request.param()
