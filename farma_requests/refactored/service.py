"""Сервіс заявок. Усі залежності передаються через конструктор."""
from .base import Request, Status
from .ports import AuditLog, Notifier, Repository


class RequestService:
    def __init__(self, repository: Repository, notifier: Notifier, audit: AuditLog):
        self._repository = repository
        self._notifier = notifier
        self._audit = audit

    def submit(self, request: Request) -> int:
        request.validate()
        rid = self._repository.add(request)
        self._audit.record(f"created {rid} {request.type_name}")
        self._notifier.send(
            f"Request #{rid} ({request.type_name}) for {request.patient} "
            f"accepted, price {request.price():.2f}"
        )
        return rid

    def approve(self, request_id: int) -> None:
        stored = self._open(request_id)
        stored.status = Status.APPROVED
        self._audit.record(f"approved {request_id}")
        self._notifier.send(f"Request #{request_id} approved")
        for message in stored.request.approval_messages(request_id):
            self._notifier.send(message)

    def reject(self, request_id: int, reason: str) -> None:
        stored = self._open(request_id)
        stored.status = Status.REJECTED
        self._audit.record(f"rejected {request_id}")
        self._notifier.send(f"Request #{request_id} rejected: {reason}")

    def summary(self, request_id: int) -> dict:
        stored = self._repository.get(request_id)
        r = stored.request
        return {
            "id": stored.id,
            "type": r.type_name,
            "patient": r.patient,
            "drug": r.drug,
            "quantity": r.quantity,
            "price": r.price(),
            "priority": r.priority,
            "status": stored.status.value,
        }

    def _open(self, request_id: int):
        stored = self._repository.get(request_id)
        if stored.status is not Status.NEW:
            raise ValueError(f"request {request_id} is not NEW")
        return stored
