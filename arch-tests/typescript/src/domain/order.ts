export interface Order {
  readonly id: string;
  readonly totalCents: number;
}

export interface OrderRepository {
  save(order: Order): void;
}
