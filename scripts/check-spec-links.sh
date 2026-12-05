#!/usr/bin/env bash
# Require a link to a spec or ADR (or a justified quick path) in commit messages and PRs.
set -euo pipefail
# shellcheck source=scripts/_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
maikit_exec check spec-links "$@"
