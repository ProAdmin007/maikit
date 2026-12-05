# Capability: cart

## Requirements

### Requirement: Add lines

Adding a SKU that is already in the cart SHALL merge the quantities; quantities SHALL be
positive integers.

#### Scenario: same SKU twice
- GIVEN a cart with 1 apple
- WHEN 2 apples are added
- THEN the cart has one line with 3 apples

### Requirement: Total

The total SHALL be the sum of unit price times quantity over all lines.

## Changes
- (initial import)
