using Shop.Domain;
using Shop.Infrastructure;

namespace Shop.Api;

public sealed class OrderEndpoint
{
    private readonly IOrderRepository _repository = new InMemoryOrderRepository();

    public Order Post(string id, long totalCents)
    {
        var order = new Order(id, totalCents);
        _repository.Save(order);
        return order;
    }
}
