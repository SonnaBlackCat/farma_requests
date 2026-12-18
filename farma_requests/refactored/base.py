"""Спільний контракт усіх типів заявок (ABC + @abstractmethod)."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import List


class Status(str, Enum):
    NEW = "NEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass
class Request(ABC):
    """Тип заявки сам знає свої правила; сервіс працює лише з цим інтерфейсом."""

    patient: str
    drug: str
    quantity: int

    # --- контракт, який зобов'язаний реалізувати кожен тип -------------
    @property
    @abstractmethod
    def type_name(self) -> str: ...

    @property
    @abstractmethod
    def priority(self) -> int: ...

    @abstractmethod
    def validate(self) -> None: ...

    @abstractmethod
    def price(self) -> float: ...

    # --- спільна логіка (без дублювання) --------------------------------
    def _require(self, **fields) -> None:
        if not self.patient or not self.drug:
            raise ValueError("patient and drug are required")
        for name, value in fields.items():
            if not value:
                raise ValueError(f"{name} is required")

    def _check_quantity(self, maximum: int) -> None:
        if not 1 <= self.quantity <= maximum:
            raise ValueError(f"quantity must be between 1 and {maximum}")

    def approval_messages(self, request_id: int) -> List[str]:
        """Додаткові сповіщення при схваленні; за замовчуванням — жодних."""
        return []
