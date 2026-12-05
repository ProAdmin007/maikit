#!/usr/bin/env bash
# Check AGENTS.md files: length, required sections, dead links, sync with .maikit/config.toml.
set -euo pipefail
# shellcheck source=scripts/_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
maikit_exec check agents-md "$@"
