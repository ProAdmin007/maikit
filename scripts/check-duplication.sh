#!/usr/bin/env bash
# Fail when duplicated code exceeds [duplication] max_percentage (wraps a pinned jscpd).
set -euo pipefail
# shellcheck source=scripts/_lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/_lib.sh"
maikit_exec check duplication "$@"
