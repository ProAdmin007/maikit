// Scenarios from specs/current/cart/spec.md.
import assert from "node:assert/strict";
import { test } from "node:test";
import {
  addLine,
  InvalidQuantityError,
  totalCents,
} from "../src/domain/cart.ts";

test("adding the same SKU twice merges the quantities", () => {
  const once = addLine([], { sku: "apple", unitPriceCents: 50, quantity: 1 });
  const twice = addLine(once, {
    sku: "apple",
    unitPriceCents: 50,
    quantity: 2,
  });
  assert.deepEqual(twice, [{ sku: "apple", unitPriceCents: 50, quantity: 3 }]);
});

test("the total is the sum of price times quantity", () => {
  const lines = addLine([], { sku: "pear", unitPriceCents: 125, quantity: 2 });
  assert.equal(totalCents(lines), 250);
});

test("a non-positive quantity is rejected", () => {
  assert.throws(
    () => addLine([], { sku: "kiwi", unitPriceCents: 10, quantity: 0 }),
    InvalidQuantityError,
  );
});
