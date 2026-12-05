# Architecture tests for Go: arch-go

Pinned: `github.com/arch-go/arch-go/v2@v2.1.2`.

Try it here: `go install github.com/arch-go/arch-go/v2@v2.1.2 && arch-go`.

Adopt it:

1. Install the pinned version in CI and for developers (never at hook time).
2. Copy `arch-go.yml` to your module root and adapt the package patterns.
3. Set `arch = "arch-go"` in `.maikit/config.toml` and add it to AGENTS.md.
