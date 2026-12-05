"""Use case: reserve stock for an order line."""

from inventory.domain.stock import StockItem, StockRepository


def reserve(repository: StockRepository, sku: str, quantity: int) -> StockItem:
    item = repository.get(sku)
    item.reserve(quantity)
    repository.save(item)
    return item
