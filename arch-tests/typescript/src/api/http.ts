import type { Order } from "../domain/order.ts";
import { InMemoryOrderRepository } from "../infrastructure/inMemoryOrderRepository.ts";

export function postOrder(id: string, totalCents: number): Order {
  const order: Order = { id, totalCents };
  new InMemoryOrderRepository().save(order);
  return order;
}
