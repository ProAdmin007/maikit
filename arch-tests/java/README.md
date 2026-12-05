# Architecture tests for Java: ArchUnit

Pinned: `com.tngtech.archunit:archunit-junit5:1.5.1` (test scope), Java 17+.

Try it here: `mvn -q test`.

Adopt it:

1. Add the dependency above to your build (Maven or Gradle).
2. Copy `src/test/java/com/example/shop/ArchitectureTest.java` into your test sources and
   change the package names. Keep a `because(...)` with a fix instruction on every rule:
   ArchUnit prints it on failure.
3. The rules run with your normal tests, so `commands.test` already covers them; leave
   `commands.arch` empty or point it at `mvn -q test -Dtest=ArchitectureTest`.
