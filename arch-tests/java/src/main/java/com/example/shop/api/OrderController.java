package com.example.shop.api;

import com.example.shop.domain.Order;
import com.example.shop.infrastructure.InMemoryOrderRepository;

public class OrderController {
    private final InMemoryOrderRepository repository = new InMemoryOrderRepository();

    public Order post(String id, long totalCents) {
        Order order = new Order(id, totalCents);
        repository.save(order);
        return order;
    }
}
