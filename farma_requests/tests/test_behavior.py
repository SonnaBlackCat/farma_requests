"""Тести поведінки. Запускаються і до рефакторингу (naive), і після (refactored)."""
import pytest

NEW = {"patient": "Ivan", "drug": "Aspirin", "quantity": 4}
REFILL = {"patient": "Olha", "drug": "Insulin", "quantity": 10, "prescription_id": "RX-1"}
URGENT = {"patient": "Petro", "drug": "Adrenaline", "quantity": 2, "doctor": "Dr. Who"}


def test_new_prescription_pricing_and_priority(impl):
    rid = impl.create(1, NEW)
    s = impl.summary(rid)
    assert (s["type"], s["price"], s["priority"], s["status"]) == ("NEW_PRESCRIPTION", 55.0, 5, "NEW")


def test_refill_pricing_and_priority(impl):
    s = impl.summary(impl.create(2, REFILL))
    assert (s["type"], s["price"], s["priority"]) == ("REFILL", 102.0, 3)


def test_urgent_pricing_and_priority(impl):
    s = impl.summary(impl.create(3, URGENT))
    assert (s["type"], s["price"], s["priority"]) == ("URGENT", 50.0, 1)


def test_ids_are_sequential(impl):
    assert [impl.create(1, NEW), impl.create(1, NEW)] == [1, 2]


@pytest.mark.parametrize("code,data,qty", [
    (1, NEW, 30), (2, REFILL, 90), (3, URGENT, 10),
])
def test_quantity_upper_bound_accepted_and_exceeded_rejected(impl, code, data, qty):
    impl.create(code, {**data, "quantity": qty})
    with pytest.raises(ValueError, match="quantity"):
        impl.create(code, {**data, "quantity": qty + 1})


@pytest.mark.parametrize("code,data", [(1, NEW), (2, REFILL), (3, URGENT)])
def test_zero_quantity_rejected(impl, code, data):
    with pytest.raises(ValueError, match="quantity"):
        impl.create(code, {**data, "quantity": 0})


@pytest.mark.parametrize("code,data", [(1, NEW), (2, REFILL), (3, URGENT)])
def test_patient_and_drug_required(impl, code, data):
    with pytest.raises(ValueError, match="patient and drug"):
        impl.create(code, {**data, "patient": ""})
    with pytest.raises(ValueError, match="patient and drug"):
        impl.create(code, {**data, "drug": ""})


def test_type_specific_required_fields(impl):
    with pytest.raises(ValueError, match="prescription_id"):
        impl.create(2, {k: v for k, v in REFILL.items() if k != "prescription_id"})
    with pytest.raises(ValueError, match="doctor"):
        impl.create(3, {k: v for k, v in URGENT.items() if k != "doctor"})


def test_unknown_type(impl):
    with pytest.raises(ValueError, match="unknown request type"):
        impl.create(99, NEW)


def test_failed_validation_does_not_consume_id_or_notify(impl):
    with pytest.raises(ValueError):
        impl.create(1, {**NEW, "quantity": 0})
    assert impl.outbox == [] and impl.log == []
    assert impl.create(1, NEW) == 1


def test_creation_notification_and_log(impl):
    rid = impl.create(1, NEW)
    assert impl.outbox == [f"Request #{rid} (NEW_PRESCRIPTION) for Ivan accepted, price 55.00"]
    assert impl.log == [f"created {rid} NEW_PRESCRIPTION"]


def test_approve_regular(impl):
    rid = impl.create(2, REFILL)
    impl.approve(rid)
    assert impl.summary(rid)["status"] == "APPROVED"
    assert impl.outbox[-1] == f"Request #{rid} approved"
    assert len(impl.outbox) == 2
    assert impl.log[-1] == f"approved {rid}"


def test_approve_urgent_pages_doctor(impl):
    rid = impl.create(3, URGENT)
    impl.approve(rid)
    assert impl.outbox[-2:] == [
        f"Request #{rid} approved",
        f"PAGER: urgent request #{rid} for Adrenaline approved",
    ]


def test_reject(impl):
    rid = impl.create(1, NEW)
    impl.reject(rid, "out of stock")
    assert impl.summary(rid)["status"] == "REJECTED"
    assert impl.outbox[-1] == f"Request #{rid} rejected: out of stock"
    assert impl.log[-1] == f"rejected {rid}"


def test_cannot_change_decided_request(impl):
    rid = impl.create(1, NEW)
    impl.approve(rid)
    with pytest.raises(ValueError, match="not NEW"):
        impl.approve(rid)
    with pytest.raises(ValueError, match="not NEW"):
        impl.reject(rid, "late")


def test_unknown_request_id(impl):
    with pytest.raises(KeyError):
        impl.approve(42)
