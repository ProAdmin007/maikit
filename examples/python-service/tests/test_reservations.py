"""Scenarios from specs/current/reservations/spec.md."""

import pytest

from inventory.domain.stock import OutOfStock
from inventory.infrastructure.memory_repository import InMemoryStockRepository
from inventory.service.reservations import reserve


def test_reserving_reduces_available_stock():
    repo = InMemoryStockRepository({"apple": 10})
    assert reserve(repo, "apple", 3).available == 7


def test_reserving_more_than_available_fails():
    repo = InMemoryStockRepository({"apple": 2})
    with pytest.raises(OutOfStock):
        reserve(repo, "apple", 3)


def test_unknown_sku_is_a_lookup_error():
    with pytest.raises(LookupError):
        reserve(InMemoryStockRepository(), "pear", 1)
