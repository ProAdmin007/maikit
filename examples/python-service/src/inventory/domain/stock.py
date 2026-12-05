"""Stock rules. Pure domain code: no I/O, no infrastructure imports (ADR-0002)."""

from dataclasses import dataclass
from typing import Protocol


class OutOfStock(Exception):
    """Raised when a reservation asks for more than is available."""


@dataclass
class StockItem:
    sku: str
    available: int

    def reserve(self, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError(f"quantity must be positive, got {quantity}")
        if quantity > self.available:
            raise OutOfStock(f"{self.sku}: requested {quantity}, available {self.available}")
        self.available -= quantity


class StockRepository(Protocol):
    def get(self, sku: str) -> StockItem: ...

    def save(self, item: StockItem) -> None: ...
