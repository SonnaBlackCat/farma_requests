"""Поліморфні типи заявок. Нова заявка = новий клас + @register_request_type."""
from dataclasses import dataclass
from typing import List

from .base import Request
from .registry import register_request_type


@register_request_type(1)
@dataclass
class NewPrescription(Request):
    MAX_QUANTITY = 30
    UNIT_PRICE = 12.5
    HANDLING_FEE = 5.0
    PRIORITY = 5

    type_name = "NEW_PRESCRIPTION"
    priority = PRIORITY

    def validate(self) -> None:
        self._require()
        self._check_quantity(self.MAX_QUANTITY)

    def price(self) -> float:
        return self.quantity * self.UNIT_PRICE + self.HANDLING_FEE


@register_request_type(2)
@dataclass
class Refill(Request):
    prescription_id: str = ""

    MAX_QUANTITY = 90
    UNIT_PRICE = 10.0
    HANDLING_FEE = 2.0
    PRIORITY = 3

    type_name = "REFILL"
    priority = PRIORITY

    def validate(self) -> None:
        self._require(prescription_id=self.prescription_id)
        self._check_quantity(self.MAX_QUANTITY)

    def price(self) -> float:
        return self.quantity * self.UNIT_PRICE + self.HANDLING_FEE


@register_request_type(3)
@dataclass
class Urgent(Request):
    doctor: str = ""

    MAX_QUANTITY = 10
    UNIT_PRICE = 12.5
    URGENT_FEE = 25.0
    PRIORITY = 1

    type_name = "URGENT"
    priority = PRIORITY

    def validate(self) -> None:
        self._require(doctor=self.doctor)
        self._check_quantity(self.MAX_QUANTITY)

    def price(self) -> float:
        return self.quantity * self.UNIT_PRICE + self.URGENT_FEE

    def approval_messages(self, request_id: int) -> List[str]:
        return [f"PAGER: urgent request #{request_id} for {self.drug} approved"]
