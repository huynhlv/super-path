from typing import TypedDict

from .statement_values import Confidence


class ExtractionField(TypedDict):
    name: str
    found: bool
    confidence: Confidence


class ExtractionSummary(TypedDict):
    """How well a PDF was read, without anything that was read from it."""

    fields: list[ExtractionField]
    transactions: int
    unread_rows: int
