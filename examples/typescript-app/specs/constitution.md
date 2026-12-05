# Constitution

Non-negotiable principles for this project. Change them only through an accepted ADR.
Replace or extend the defaults below with what is specific to this project; keep it short.

1. **Traceable changes.** Every non-trivial change links to a spec in `specs/` or an ADR in
   `docs/adr/`. Small fixes use the quick path and say why.
2. **Tests prove the spec.** Every acceptance scenario has an automated test.
3. **Errors are never hidden.** No empty catch blocks or swallowed exceptions; failures are
   handled, logged with context or propagated.
4. **Reuse before writing.** Duplicated logic is refactored into one place.
5. **Boundaries are decisions.** Architecture rules live in ADRs and are enforced by the
   architecture tests; changing a boundary requires a new ADR.
6. **Humans own the code.** The person who opens a pull request can explain every line of
   it in their own words, whoever or whatever wrote it.
