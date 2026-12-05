package main

import (
	"fmt"
	"os"

	"example.com/shop/internal/domain"
	"example.com/shop/internal/infrastructure"
)

func main() {
	repo := infrastructure.NewInMemoryOrderRepository()
	if err := repo.Save(domain.Order{ID: "o-1", TotalCents: 1999}); err != nil {
		fmt.Fprintln(os.Stderr, "save order:", err)
		os.Exit(1)
	}
	fmt.Println("saved o-1")
}
