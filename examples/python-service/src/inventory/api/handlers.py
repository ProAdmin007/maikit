"""HTTP-style handlers: translate requests to use cases and errors to status codes."""

from inventory.domain.stock import OutOfStock
from inventory.infrastructure.memory_repository import InMemoryStockRepository
from inventory.service.reservations import reserve

REPOSITORY = InMemoryStockRepository({"apple": 10})


def post_reservation(sku: str, quantity: int) -> tuple[int, dict]:
    try:
        item = reserve(REPOSITORY, sku, quantity)
    except OutOfStock as exc:
        return 409, {"error": str(exc)}
    except LookupError as exc:
        return 404, {"error": str(exc)}
    return 200, {"sku": item.sku, "available": item.available}
