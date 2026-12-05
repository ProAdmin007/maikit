using NetArchTest.Rules;
using Xunit;

namespace Shop.Tests;

/// <summary>Architecture rules as tests: `dotnet test` fails when a boundary is crossed.</summary>
public class ArchitectureTests
{
    private static readonly System.Reflection.Assembly ShopAssembly = typeof(Shop.Domain.Order).Assembly;

    [Fact]
    public void Domain_does_not_depend_on_infrastructure_or_api()
    {
        var result = Types.InAssembly(ShopAssembly)
            .That().ResideInNamespace("Shop.Domain")
            .ShouldNot().HaveDependencyOnAny("Shop.Infrastructure", "Shop.Api")
            .GetResult();

        Assert.True(result.IsSuccessful,
            "Shop.Domain must not depend on Shop.Infrastructure or Shop.Api (architecture ADR). " +
            $"Offending types: {string.Join(", ", result.FailingTypeNames ?? new List<string>())}. " +
            "Fix: define an interface in Shop.Domain and implement it in Shop.Infrastructure.");
    }

    [Fact]
    public void Only_api_uses_infrastructure()
    {
        var result = Types.InAssembly(ShopAssembly)
            .That().ResideInNamespace("Shop")
            .And().DoNotResideInNamespace("Shop.Api")
            .And().DoNotResideInNamespace("Shop.Infrastructure")
            .And().DoNotResideInNamespace("Shop.Tests")
            .ShouldNot().HaveDependencyOn("Shop.Infrastructure")
            .GetResult();

        Assert.True(result.IsSuccessful,
            $"Only Shop.Api may use Shop.Infrastructure. Offending types: {string.Join(", ", result.FailingTypeNames ?? new List<string>())}. " +
            "Fix: inject the implementation from Shop.Api.");
    }
}
