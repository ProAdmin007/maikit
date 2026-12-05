# maikit constitution

Non-negotiable principles for maikit. A change that conflicts with one of these
needs an ADR that amends this file first.

1. **Enforcement over instruction.** Anything that must happen is a deterministic
   check (hook, pre-commit, CI). Instructions only explain what the checks enforce.
2. **Error messages are prompts.** Every failing check says what is wrong, where,
   and exactly how to fix it, so an agent or a human can continue without searching.
3. **Short instructions.** `AGENTS.md` files stay under 80 lines and contain no
   information that can be derived from the code.
4. **Traceability.** Every non-trivial change links to a spec or ADR a human can read.
5. **Reuse over rebuild.** Use pinned, established tools (pre-commit, gitleaks, jscpd,
   import-linter, dependency-cruiser, ArchUnit, NetArchTest, arch-go). Build only the
   glue that does not exist.
6. **Fail safe.** Shell scripts use `set -euo pipefail`. The installer never writes
   outside the target repository and never overwrites without `--force`.
7. **Nothing from the internet at hook time.** Agent hooks run only locally installed
   tools; they never download or execute remote code.
8. **Small and tested.** Every script has tests for success and failure cases.
   Fewer, well-tested parts beat many half-working ones.
9. **English for code and docs.** Templates and documentation are in English; the
   README carries a short Dutch summary.
