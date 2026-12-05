from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Order:
    order_id: str
    total_cents: int


class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...
