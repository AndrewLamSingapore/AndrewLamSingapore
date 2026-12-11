"""Strict validators that return the original value without coercion."""
from __future__ import annotations

import math


def require_nonblank(value: object, *, field: str = "value") -> str:
    """Require a non-whitespace string; preserve original whitespace."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonblank string")
    return value


def require_positive_finite(value: object, *, field: str = "value") -> int | float:
    """Require a finite positive int/float, rejecting bool and coercion."""
    if type(value) not in (int, float) or value <= 0:
        raise ValueError(f"{field} must be a finite positive number")
    try:
        valid = math.isfinite(value)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError(f"{field} must be a finite positive number")
    return value
