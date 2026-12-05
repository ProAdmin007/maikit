// Cart rules. Pure domain code: no I/O, no infrastructure imports (ADR-0002).

export interface CartLine {
  readonly sku: string;
  readonly unitPriceCents: number;
  readonly quantity: number;
}

export interface CartRepository {
  load(cartId: string): CartLine[];
  save(cartId: string, lines: CartLine[]): void;
}

export class InvalidQuantityError extends Error {}

export function addLine(
  lines: readonly CartLine[],
  line: CartLine,
): CartLine[] {
  if (!Number.isInteger(line.quantity) || line.quantity <= 0) {
    throw new InvalidQuantityError(
      `quantity must be a positive integer, got ${line.quantity}`,
    );
  }
  const existing = lines.find((l) => l.sku === line.sku);
  if (!existing) {
    return [...lines, line];
  }
  return lines.map((l) =>
    l.sku === line.sku ? { ...l, quantity: l.quantity + line.quantity } : l,
  );
}

export function totalCents(lines: readonly CartLine[]): number {
  return lines.reduce((sum, l) => sum + l.unitPriceCents * l.quantity, 0);
}
