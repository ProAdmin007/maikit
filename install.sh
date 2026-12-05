#!/usr/bin/env bash
# Install maikit into a target repository.
#
#   ./install.sh [--target DIR] [--dry-run] [--force | --upgrade] [--tools LIST] [--lang LIST]
#
# Idempotent: a second run changes nothing. Existing files that differ from the kit's
# version are kept and the kit's version is written next to them as <file>.kit-new,
# unless --force is given. Nothing is written outside the target directory, and
# nothing is downloaded.
set -euo pipefail
shopt -u patsub_replacement 2>/dev/null || true # keep '&' literal in ${var//x/y}

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"$/\1/p' "$KIT_DIR/scripts/lib/maikit/__init__.py")"
ALL_TOOLS="claude codex cursor copilot"
ALL_LANGS="python typescript java dotnet go"

TARGET="."
DRY_RUN=0
FORCE=0
UPGRADE=0
TOOLS="claude,codex,cursor,copilot"
LANGS=""

usage() {
  cat <<EOF
maikit ${VERSION} installer

Usage: install.sh [options]

  --target DIR     repository to install into (default: current directory)
  --dry-run, -n    show what would happen; write nothing
  --force, -f      overwrite files that differ from the kit's version
  --upgrade, -u    update only kit-owned files in .maikit/ (scripts, arch-test examples,
                   ruff.toml) and remove obsolete ones; leaves everything else alone
  --tools LIST     agent integrations, comma-separated (default: ${TOOLS})
                   claude  -> CLAUDE.md, .claude/settings.json (hooks), .claude/commands/
                   codex   -> AGENTS.md only (read natively)
                   cursor  -> .cursor/rules/maikit.mdc
                   copilot -> .github/copilot-instructions.md
  --lang LIST      languages, comma-separated, instead of auto-detection
                   (${ALL_LANGS// /, })
  --help, -h       show this help
EOF
}

die() {
  printf 'install.sh: %s\n' "$1" >&2
  [ -n "${2:-}" ] && printf '  Fix: %s\n' "$2" >&2
  exit 2
}

contains() { # contains "<space separated list>" word
  case " $1 " in *" $2 "*) return 0 ;; *) return 1 ;; esac
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target | -t)
      [ $# -ge 2 ] || die "--target needs a directory" "install.sh --target path/to/repo"
      TARGET="$2"
      shift 2
      ;;
    --target=*) TARGET="${1#*=}" && shift ;;
    --dry-run | -n) DRY_RUN=1 && shift ;;
    --force | -f) FORCE=1 && shift ;;
    --upgrade | -u) UPGRADE=1 && shift ;;
    --tools)
      [ $# -ge 2 ] || die "--tools needs a list" "--tools claude,cursor"
      TOOLS="$2"
      shift 2
      ;;
    --tools=*) TOOLS="${1#*=}" && shift ;;
    --lang)
      [ $# -ge 2 ] || die "--lang needs a list" "--lang python,typescript"
      LANGS="$2"
      shift 2
      ;;
    --lang=*) LANGS="${1#*=}" && shift ;;
    --help | -h) usage && exit 0 ;;
    *) die "unknown option: $1" "run install.sh --help" ;;
  esac
done

TOOLS="${TOOLS//,/ }"
for tool in $TOOLS; do
  contains "$ALL_TOOLS" "$tool" || die "unknown tool '$tool'" "use any of: ${ALL_TOOLS// /, }"
done
LANGS="${LANGS//,/ }"
for lang in $LANGS; do
  contains "$ALL_LANGS" "$lang" || die "unknown language '$lang'" "use any of: ${ALL_LANGS// /, }"
done

[ -d "$TARGET" ] || die "target directory does not exist: $TARGET" "create it, or pass an existing repository with --target"
TARGET="$(cd "$TARGET" && pwd -P)"
HOME_DIR="$(cd ~ 2>/dev/null && pwd -P || echo "")"
[ "$TARGET" != "/" ] || die "refusing to install into /" "pass a repository directory with --target"
[ "$TARGET" != "$HOME_DIR" ] || die "refusing to install into your home directory" "pass a repository directory with --target"
[ "$TARGET" != "$KIT_DIR" ] || die "refusing to install maikit into its own source tree" "run it against your project: install.sh --target ../my-project"

# ----------------------------------------------------------------------------- detection

has_file() { # has_file <name pattern>... : any match within 3 levels, skipping vendored dirs
  local pattern
  for pattern in "$@"; do
    if find "$TARGET" -maxdepth 3 \( -name node_modules -o -name .git -o -name .venv -o -name venv \
      -o -name vendor -o -name .maikit -o -name target -o -name bin -o -name obj \) -prune \
      -o -name "$pattern" -print 2>/dev/null | grep -q .; then
      return 0
    fi
  done
  return 1
}

root_has() { [ -e "$TARGET/$1" ]; }

if [ -z "$LANGS" ]; then
  has_file pyproject.toml setup.py setup.cfg requirements.txt Pipfile && LANGS="$LANGS python"
  has_file package.json && LANGS="$LANGS typescript"
  has_file pom.xml build.gradle build.gradle.kts && LANGS="$LANGS java"
  has_file '*.csproj' '*.fsproj' '*.sln' && LANGS="$LANGS dotnet"
  has_file go.mod && LANGS="$LANGS go"
  LANGS="${LANGS# }"
fi

# ----------------------------------------------------------------------------- commands

SETUP="" FORMAT="" LINT="" TEST="" TEST_FAST="" ARCH="" ON_EDIT=""

add() { # add VAR "command": append with ' && '
  local name="$1" value="$2" current
  [ -n "$value" ] || return 0
  current="${!name}"
  if [ -n "$current" ]; then
    printf -v "$name" '%s && %s' "$current" "$value"
  else
    printf -v "$name" '%s' "$value"
  fi
}

on_edit() { # on_edit "<pattern>" "cmd1" ["cmd2"]
  local pattern="$1" list="" cmd
  shift
  for cmd in "$@"; do list="${list:+$list, }\"$cmd\""; done
  ON_EDIT="${ON_EDIT}[[on_edit]]
pattern = \"$pattern\"
run = [$list]

"
}

pkg_has() { root_has package.json && grep -q "\"$1\"" "$TARGET/package.json"; }

for lang in $LANGS; do
  case "$lang" in
    python)
      deps=""
      root_has requirements.txt && deps="$deps -r requirements.txt"
      root_has requirements-dev.txt && deps="$deps -r requirements-dev.txt"
      { root_has pyproject.toml || root_has setup.py; } && deps="$deps -e ."
      add SETUP "python -m pip install${deps} ruff==0.17.6 pytest==9.2.0"
      add FORMAT "ruff format ."
      add LINT "ruff check ."
      add TEST "python -m pytest -q"
      add TEST_FAST "python -m pytest -q -x"
      on_edit "*.py" "ruff format {file}" "ruff check --fix {file}"
      if root_has .importlinter; then
        add ARCH "lint-imports"
        SETUP="${SETUP/ruff==/import-linter==2.17 ruff==}"
      fi
      ;;
    typescript)
      if root_has pnpm-lock.yaml; then
        add SETUP "pnpm install --frozen-lockfile"
      elif root_has yarn.lock; then
        add SETUP "yarn install --frozen-lockfile"
      elif root_has package-lock.json; then
        add SETUP "npm ci"
      elif root_has package.json; then
        add SETUP "npm install"
      fi
      fmt="" lnt=""
      if pkg_has prettier; then
        add FORMAT "npx --no-install prettier --write ."
        fmt="npx --no-install prettier --write {file}"
      fi
      if pkg_has eslint; then
        add LINT "npx --no-install eslint ."
        lnt="npx --no-install eslint --fix {file}"
      elif root_has tsconfig.json && pkg_has typescript; then
        add LINT "npx --no-install tsc --noEmit"
      fi
      if [ -n "$fmt$lnt" ]; then
        # shellcheck disable=SC2086 # intentional: drop empty entries
        on_edit "*.{js,jsx,mjs,cjs,ts,tsx,mts,cts}" ${fmt:+"$fmt"} ${lnt:+"$lnt"}
      fi
      if root_has package.json && grep -q '"test"[[:space:]]*:' "$TARGET/package.json"; then
        add TEST "npm test"
        add TEST_FAST "npm test"
      fi
      for cfg in .dependency-cruiser.cjs .dependency-cruiser.js; do
        if root_has "$cfg"; then
          add ARCH "npx --no-install depcruise src --config $cfg --output-type err-long"
          break
        fi
      done
      ;;
    java)
      if root_has pom.xml; then
        if root_has mvnw; then mvn="./mvnw"; else mvn="mvn"; fi
        add TEST "$mvn -q test"
        add TEST_FAST "$mvn -q test"
      elif root_has build.gradle || root_has build.gradle.kts; then
        if root_has gradlew; then gradle="./gradlew"; else gradle="gradle"; fi
        add TEST "$gradle test"
        add TEST_FAST "$gradle test"
      fi
      ;;
    dotnet)
      add SETUP "dotnet restore"
      add FORMAT "dotnet format"
      add LINT "dotnet format --verify-no-changes"
      add TEST "dotnet test"
      add TEST_FAST "dotnet test"
      ;;
    go)
      add SETUP "go mod download"
      add FORMAT "gofmt -w ."
      add LINT "go vet ./..."
      add TEST "go test ./..."
      add TEST_FAST "go test ./..."
      on_edit "*.go" "gofmt -w {file}"
      root_has arch-go.yml && add ARCH "arch-go"
      ;;
  esac
done

# ----------------------------------------------------------------------------- writing

CREATED=0 UNCHANGED=0 CONFLICTS=0 OVERWRITTEN=0 KEPT=0

say() { printf '  %-10s %s\n' "$1" "$2"; }

inside_target() { # the deepest existing ancestor of $1 must resolve inside TARGET
  local dir
  dir="$(dirname "$1")"
  while [ ! -d "$dir" ]; do dir="$(dirname "$dir")"; done
  dir="$(cd "$dir" && pwd -P)"
  case "$dir/" in "$TARGET"/*) return 0 ;; *) return 1 ;; esac
}

write_file() { # write_file <dest> <content> <mode>
  [ "$DRY_RUN" = 1 ] && return 0
  inside_target "$1" || die "refusing to write outside the target: $1" "remove the symlink that points outside the repository"
  mkdir -p "$(dirname "$1")"
  printf '%s\n' "$2" >"$1"
  [ "$3" = x ] && chmod +x "$1"
  return 0
}

place() { # place <relative path> <content> [x]
  local rel="$1" content="$2" mode="${3:-}" dest="$TARGET/$1"
  case "$rel" in /* | *..*) die "internal error: unsafe path $rel" ;; esac
  if [ ! -e "$dest" ]; then
    write_file "$dest" "$content" "$mode"
    say create "$rel"
    CREATED=$((CREATED + 1))
  elif [ "$(cat "$dest")" = "$content" ]; then
    say unchanged "$rel"
    UNCHANGED=$((UNCHANGED + 1))
  elif [ "$FORCE" = 1 ]; then
    write_file "$dest" "$content" "$mode"
    say overwrite "$rel"
    OVERWRITTEN=$((OVERWRITTEN + 1))
  elif [ -e "$dest.kit-new" ] && [ "$(cat "$dest.kit-new")" = "$content" ]; then
    say kept "$rel (kit version waits in $rel.kit-new)"
    KEPT=$((KEPT + 1))
  else
    write_file "$dest.kit-new" "$content" "$mode"
    say conflict "$rel (yours kept; kit version in $rel.kit-new: merge by hand)"
    CONFLICTS=$((CONFLICTS + 1))
  fi
}

copy() { # copy <kit relative source> <target relative dest>
  local mode=""
  case "$1" in *.sh | */maikit) mode=x ;; esac
  place "$2" "$(cat "$KIT_DIR/$1")" "$mode"
}

copy_tree() { # copy_tree <kit relative dir> <target relative dir>
  local file rel
  while IFS= read -r file; do
    rel="${file#"$KIT_DIR/$1/"}"
    copy "$1/$rel" "$2/$rel"
  done < <(find "$KIT_DIR/$1" \( -name node_modules -o -name __pycache__ -o -name .import_linter_cache \
    -o -name bin -o -name obj -o -name target \) -prune -o -type f -print | LC_ALL=C sort)
}

render() { # render <kit relative template>: substitute placeholders, drop lines with empty commands
  local text line out=""
  text="$(cat "$KIT_DIR/$1")"
  text="${text//\{\{SETUP\}\}/$SETUP}"
  text="${text//\{\{FORMAT\}\}/$FORMAT}"
  text="${text//\{\{LINT\}\}/$LINT}"
  text="${text//\{\{TEST\}\}/$TEST}"
  text="${text//\{\{TEST_FAST\}\}/$TEST_FAST}"
  text="${text//\{\{ARCH\}\}/$ARCH}"
  text="${text//\{\{ON_EDIT\}\}/$ON_EDIT}"
  text="${text//\{\{DATE\}\}/${MAIKIT_TODAY:-$(date +%Y-%m-%d)}}"
  text="${text//\{\{ADR_NUMBER\}\}/${ADR_NUMBER:-0001}}"
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in *'``'*) continue ;; esac # a command line whose command is empty
    out="$out$line"$'\n'
  done <<<"$text"
  printf '%s' "${out%$'\n'}"
}

# ----------------------------------------------------------------------------- upgrade

REMOVED=0

remove_stale() { # remove_stale <kit relative dir> <target relative dir>: delete kit files the kit no longer has
  local file rel
  [ -d "$TARGET/$2" ] || return 0
  while IFS= read -r file; do
    rel="${file#"$TARGET/$2/"}"
    [ -e "$KIT_DIR/$1/$rel" ] && continue
    say remove "$2/$rel"
    REMOVED=$((REMOVED + 1))
    [ "$DRY_RUN" = 1 ] || rm -f "$file"
  done < <(find "$TARGET/$2" -type f | LC_ALL=C sort)
  [ "$DRY_RUN" = 1 ] || find "$TARGET/$2" -mindepth 1 -type d -empty -delete
}

if [ "$UPGRADE" = 1 ]; then
  [ -f "$TARGET/.maikit/config.toml" ] || die "no maikit installation found in $TARGET" "install first: install.sh --target $TARGET"
  FORCE=1 # only kit-owned files are touched below
  OLD_VERSION="$(cat "$TARGET/.maikit/VERSION" 2>/dev/null || echo unknown)"
  [ "$DRY_RUN" = 1 ] && echo "maikit upgrade: dry run, nothing will be written."
  echo "maikit upgrade ${OLD_VERSION} -> ${VERSION} in $TARGET"
  echo "  only kit-owned files in .maikit/ change; AGENTS.md, ADRs, specs and config.toml are left alone"
  echo
  copy_tree scripts .maikit/scripts
  remove_stale scripts .maikit/scripts
  for dir in "$TARGET"/.maikit/arch-tests/*/; do
    [ -d "$dir" ] || continue
    lang="$(basename "$dir")"
    if [ -d "$KIT_DIR/arch-tests/$lang" ]; then
      copy_tree "arch-tests/$lang" ".maikit/arch-tests/$lang"
      remove_stale "arch-tests/$lang" ".maikit/arch-tests/$lang"
    fi
  done
  copy templates/maikit/ruff.toml .maikit/ruff.toml
  place .maikit/VERSION "$VERSION"
  echo
  echo "Done: $CREATED created, $UNCHANGED unchanged, $OVERWRITTEN updated, $REMOVED removed."
  [ "$DRY_RUN" = 1 ] && echo "(dry run: nothing was written)"
  echo "Templates for team-owned files may have changed too: see them with install.sh --dry-run."
  exit 0
fi

# ----------------------------------------------------------------------------- install

[ "$DRY_RUN" = 1 ] && echo "maikit ${VERSION}: dry run, nothing will be written."
echo "maikit ${VERSION} -> $TARGET"
echo "  languages: ${LANGS:-none detected}    tools: ${TOOLS// /,}"
echo

# Kit machinery (ADR-0002): .maikit/
copy_tree scripts .maikit/scripts
place .maikit/VERSION "$VERSION"
place .maikit/config.toml "$(render templates/maikit/config.toml.tmpl)"
copy templates/maikit/ruff.toml .maikit/ruff.toml
for lang in $LANGS; do
  copy_tree "arch-tests/$lang" ".maikit/arch-tests/$lang"
done

# Layer 1: rules for agents
place AGENTS.md "$(render templates/AGENTS.md.tmpl)"
if contains "$TOOLS" claude; then
  copy templates/CLAUDE.md.tmpl CLAUDE.md
  copy templates/.claude/settings.json .claude/settings.json
  copy_tree templates/.claude/commands .claude/commands
fi
contains "$TOOLS" cursor && copy templates/.cursor/rules/maikit.mdc .cursor/rules/maikit.mdc
contains "$TOOLS" copilot && copy templates/.github/copilot-instructions.md .github/copilot-instructions.md

# Layer 2: specs
place specs/constitution.md "$(render templates/constitution.md.tmpl)"
copy_tree templates/specs/changes/_template specs/changes/_template

# Layer 3: decisions
copy templates/adr/0000-template.md docs/adr/0000-template.md
existing_adr="$(find "$TARGET/docs/adr" -maxdepth 1 -name '[0-9][0-9][0-9][0-9]-adopt-maikit.md' 2>/dev/null | head -1 || true)"
if [ -n "$existing_adr" ]; then
  say kept "docs/adr/$(basename "$existing_adr") (decision records are never rewritten)"
  KEPT=$((KEPT + 1))
else
  last="$(find "$TARGET/docs/adr" -maxdepth 1 -name '[0-9][0-9][0-9][0-9]-*.md' 2>/dev/null |
    sed 's#.*/\([0-9]\{4\}\)-.*#\1#' | LC_ALL=C sort | tail -1 || true)"
  ADR_NUMBER="$(printf '%04d' $((10#${last:-0000} + 1)))"
  place "docs/adr/${ADR_NUMBER}-adopt-maikit.md" "$(render templates/adr/0001-adopt-maikit.md)"
fi

# Layers 4 and 5: enforcement and review
copy templates/.pre-commit-config.yaml .pre-commit-config.yaml
copy templates/.github/workflows/ai-quality-gates.yml .github/workflows/ai-quality-gates.yml
copy templates/.github/pull_request_template.md .github/pull_request_template.md

echo
echo "Done: $CREATED created, $UNCHANGED unchanged, $OVERWRITTEN overwritten, $CONFLICTS conflict(s), $KEPT kept."
[ "$DRY_RUN" = 1 ] && echo "(dry run: nothing was written)"
if [ "$CONFLICTS" -gt 0 ]; then
  echo "Merge each <file>.kit-new into <file> by hand, then delete the .kit-new file."
fi
cat <<EOF

Next steps:
  1. Read AGENTS.md: check the commands and add your project's forbidden patterns.
  2. pip install pre-commit==4.7.0 && pre-commit install
  3. Architecture tests: start from .maikit/arch-tests/<language>/README.md, then set
     commands.arch in .maikit/config.toml and the same line in AGENTS.md.
  4. Run .maikit/scripts/maikit run lint test and pre-commit run --all-files.
  5. Commit on a branch, open a pull request and accept the adopt-maikit ADR in review.
EOF
