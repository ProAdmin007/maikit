using Shop.Domain;

namespace Shop.Infrastructure;

public sealed class InMemoryOrderRepository : IOrderRepository
{
    private readonly Dictionary<string, Order> _orders = new();

    public void Save(Order order) => _orders[order.Id] = order;
}
