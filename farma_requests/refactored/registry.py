"""Реєстр типів: клієнт створює заявки за кодом і не знає конкретних класів."""
import dataclasses
from typing import Callable, Dict, Type

from .base import Request

_REGISTRY: Dict[int, Type[Request]] = {}


def register_request_type(code: int) -> Callable[[Type[Request]], Type[Request]]:
    def decorator(cls: Type[Request]) -> Type[Request]:
        if code in _REGISTRY:
            raise ValueError(f"request type code {code} already registered")
        _REGISTRY[code] = cls
        return cls
    return decorator


def create_request(code: int, data: dict) -> Request:
    try:
        cls = _REGISTRY[code]
    except KeyError:
        raise ValueError("unknown request type") from None
    known = {f.name for f in dataclasses.fields(cls)}
    kwargs = {k: v for k, v in data.items() if k in known}
    kwargs.setdefault("patient", "")
    kwargs.setdefault("drug", "")
    kwargs.setdefault("quantity", 0)
    return cls(**kwargs)
