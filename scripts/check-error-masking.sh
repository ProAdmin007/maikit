#!/usr/bin/env bash
# Find empty catch/except blocks and swallowed errors (Python, JS/TS, Java, C#, Kotlin, Go, ...).
set -euo pipefail
# shellcheck source=scripts/_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
maikit_exec check error-masking "$@"
