# Architecture tests for Python: import-linter

Pinned tool: `import-linter==2.17`. Contracts live in `.importlinter`.

Try it here: `pip install import-linter==2.17 && PYTHONPATH=src lint-imports`.

Adopt it:

1. Copy `.importlinter` to your repository root and set `root_package` to your package.
2. Rename the layers and modules to yours; record the boundaries in an ADR and name
   that ADR in each contract's `name` so the failure message points to it.
3. Set `arch = "lint-imports"` in `.maikit/config.toml` (prefix `PYTHONPATH=src ` for a
   src layout) and add the same command to AGENTS.md.

A broken contract prints the contract name and the offending import chain, e.g.
`shop.domain.order -> shop.infrastructure.repository`.
