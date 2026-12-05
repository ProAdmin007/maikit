from shop.infrastructure.repository import InMemoryOrderRepository
from shop.service.checkout import checkout


def post_order(order_id: str, total_cents: int) -> dict:
    order = checkout(InMemoryOrderRepository(), order_id, total_cents)
    return {"id": order.order_id, "total": order.total_cents}
