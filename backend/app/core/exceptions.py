"""Typed domain and runtime exceptions for NovaMart Voice AI."""

from __future__ import annotations


class NovaMartError(Exception):
    """Base application error."""


class NotFoundError(NovaMartError):
    """Raised when a requested entity does not exist."""


class ValidationError(NovaMartError):
    """Raised when a business rule validation fails."""


class InsufficientStockError(ValidationError):
    """Raised when requested quantity exceeds available inventory."""


class OrderStateError(ValidationError):
    """Raised when an order cannot be modified or cancelled in its current status."""


class ProviderConfigError(NovaMartError):
    """Raised when a required voice/LLM provider is not configured."""

