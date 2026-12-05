namespace Shop.Domain;

public sealed record Order(string Id, long TotalCents);

public interface IOrderRepository
{
    void Save(Order order);
}
