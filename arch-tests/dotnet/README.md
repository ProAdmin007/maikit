# Architecture tests for .NET: NetArchTest

Pinned: `NetArchTest.Rules 1.3.2` with xUnit 2.9.3, .NET 10.

Try it here: `dotnet test`.

Adopt it:

1. Add a test project referencing your assemblies and `NetArchTest.Rules`.
2. Copy `ArchitectureTests.cs`, change the namespaces, and keep the failure message with
   the offending types and a fix instruction: it is what the agent or developer reads.
3. The rules run with `dotnet test`, so `commands.test` covers them.
