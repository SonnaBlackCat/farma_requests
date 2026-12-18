"""Перевірка архітектурних вимог до refactored-версії."""
import inspect
from dataclasses import dataclass

import pytest

from farma_requests.refactored import (InMemoryAuditLog, InMemoryNotifier,
                                       InMemoryRepository, Request,
                                       RequestService, create_request,
                                       register_request_type)
from farma_requests.refactored.types import NewPrescription


def make_service():
    notifier = InMemoryNotifier()
    svc = RequestService(InMemoryRepository(), notifier, InMemoryAuditLog())
    return svc, notifier


def test_request_is_abstract():
    with pytest.raises(TypeError):
        Request(patient="a", drug="b", quantity=1)


def test_incomplete_subclass_cannot_be_instantiated():
    @dataclass
    class Broken(Request):
        pass

    with pytest.raises(TypeError):
        Broken(patient="a", drug="b", quantity=1)


def test_dependencies_visible_from_constructor():
    params = list(inspect.signature(RequestService.__init__).parameters)
    assert params == ["self", "repository", "notifier", "audit"]


def test_new_type_added_without_changing_client_code():
    """Новий тип підключається окремим класом; RequestService і клієнт не змінюються."""

    @register_request_type(900)
    @dataclass
    class Sample(Request):
        type_name = "SAMPLE"
        priority = 9

        def validate(self):
            self._require()
            self._check_quantity(1)

        def price(self):
            return 0.0

    svc, notifier = make_service()
    rid = svc.submit(create_request(900, {"patient": "Anna", "drug": "Vit C", "quantity": 1}))
    svc.approve(rid)
    assert svc.summary(rid)["type"] == "SAMPLE"
    assert notifier.outbox[-1] == f"Request #{rid} approved"


def test_duplicate_registration_rejected():
    with pytest.raises(ValueError, match="already registered"):
        register_request_type(1)(NewPrescription)
