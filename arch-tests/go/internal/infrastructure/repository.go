// Package infrastructure implements the domain's ports.
package infrastructure

import "example.com/shop/internal/domain"

// InMemoryOrderRepository stores orders in memory.
type InMemoryOrderRepository struct {
	orders map[string]domain.Order
}

// NewInMemoryOrderRepository returns an empty repository.
func NewInMemoryOrderRepository() *InMemoryOrderRepository {
	return &InMemoryOrderRepository{orders: map[string]domain.Order{}}
}

// Save stores the order.
func (r *InMemoryOrderRepository) Save(order domain.Order) error {
	r.orders[order.ID] = order
	return nil
}
