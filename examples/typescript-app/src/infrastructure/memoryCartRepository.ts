import type { CartLine, CartRepository } from "../domain/cart.ts";

export class MemoryCartRepository implements CartRepository {
  private readonly carts = new Map<string, CartLine[]>();

  load(cartId: string): CartLine[] {
    return this.carts.get(cartId) ?? [];
  }

  save(cartId: string, lines: CartLine[]): void {
    this.carts.set(cartId, lines);
  }
}
