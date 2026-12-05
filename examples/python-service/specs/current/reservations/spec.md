# Capability: reservations

## Requirements

### Requirement: Reserve stock

The service SHALL reduce available stock by the reserved quantity and SHALL refuse
reservations above the available stock.

#### Scenario: enough stock
- GIVEN 10 apples available
- WHEN 3 are reserved
- THEN 7 remain

#### Scenario: not enough stock
- GIVEN 2 apples available
- WHEN 3 are reserved
- THEN the reservation fails with OutOfStock and stock is unchanged

## Changes
- (initial import)
