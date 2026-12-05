# Architecture tests for TypeScript/JavaScript: dependency-cruiser

Pinned tools: `dependency-cruiser@18.9.0`, `typescript@6.0.3` (parser).

Try it here: `npm install && npm run arch`.

Adopt it:

1. `npm install --save-dev --save-exact dependency-cruiser@18.9.0`
2. Copy `.dependency-cruiser.cjs` to your repository root; adapt the `path` patterns to
   your folders and keep a fix instruction in every rule's `comment`.
3. Set `arch = "npx --no-install depcruise src --config .dependency-cruiser.cjs --output-type err-long"`
   in `.maikit/config.toml` (err-long prints each rule's fix comment) and add it to AGENTS.md.
