// Package domain holds the business rules; it must not import infrastructure.
package domain

// Order is a placed order.
type Order struct {
	ID         string
	TotalCents int64
}

// OrderRepository is implemented by infrastructure.
type OrderRepository interface {
	Save(order Order) error
}
