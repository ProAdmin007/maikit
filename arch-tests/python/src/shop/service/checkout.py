from shop.domain.order import Order, OrderRepository


def checkout(repository: OrderRepository, order_id: str, total_cents: int) -> Order:
    order = Order(order_id, total_cents)
    repository.save(order)
    return order
