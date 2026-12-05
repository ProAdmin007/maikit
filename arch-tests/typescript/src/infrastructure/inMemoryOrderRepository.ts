import type { Order, OrderRepository } from "../domain/order.ts";

export class InMemoryOrderRepository implements OrderRepository {
  readonly orders = new Map<string, Order>();

  save(order: Order): void {
    this.orders.set(order.id, order);
  }
}
