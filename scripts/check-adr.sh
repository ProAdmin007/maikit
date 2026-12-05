#!/usr/bin/env bash
# Check ADRs: valid status, superseded ADRs point to an accepted successor, gap-free numbering.
set -euo pipefail
# shellcheck source=scripts/_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
maikit_exec check adr "$@"
