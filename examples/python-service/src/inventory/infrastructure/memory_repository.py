"""In-memory implementation of the domain's StockRepository."""

from inventory.domain.stock import StockItem


class InMemoryStockRepository:
    def __init__(self, items: dict[str, int] | None = None) -> None:
        self._items = {sku: StockItem(sku, qty) for sku, qty in (items or {}).items()}

    def get(self, sku: str) -> StockItem:
        try:
            return self._items[sku]
        except KeyError:
            raise LookupError(f"unknown SKU {sku!r}") from None

    def save(self, item: StockItem) -> None:
        self._items[item.sku] = item
