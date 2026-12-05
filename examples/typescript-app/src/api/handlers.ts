import {
  addLine,
  InvalidQuantityError,
  totalCents,
  type CartLine,
} from "../domain/cart.ts";
import { MemoryCartRepository } from "../infrastructure/memoryCartRepository.ts";

const repository = new MemoryCartRepository();

export function postLine(
  cartId: string,
  line: CartLine,
): { status: number; body: unknown } {
  try {
    const lines = addLine(repository.load(cartId), line);
    repository.save(cartId, lines);
    return { status: 200, body: { totalCents: totalCents(lines) } };
  } catch (error) {
    if (error instanceof InvalidQuantityError) {
      return { status: 400, body: { error: error.message } };
    }
    throw error;
  }
}
