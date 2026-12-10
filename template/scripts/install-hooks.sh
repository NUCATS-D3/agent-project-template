#!/bin/sh
# Add the sensitive-data check (scripts/check_sensitive.py) to this repository's
# pre-commit hook. Safe to rerun. Run it once after cloning.
#
# With Beads, git's hooks live in .beads/hooks (core.hooksPath). The check is
# appended outside the Beads markers, so `bd hooks install` keeps it.
set -eu
root=$(git rev-parse --show-toplevel)
cd "$root"

if [ -d .beads/hooks ] && command -v bd >/dev/null 2>&1 && [ -z "$(git config core.hooksPath || true)" ]; then
  bd hooks install >/dev/null
fi

hooks=$(git config core.hooksPath || true)
[ -n "$hooks" ] || hooks=$(git rev-parse --git-path hooks)
case $hooks in /*) ;; *) hooks="$root/$hooks" ;; esac
mkdir -p "$hooks"
hook="$hooks/pre-commit"
[ -f "$hook" ] || printf '#!/bin/sh\n' > "$hook"

if ! grep -q 'check_sensitive.py' "$hook"; then
  cat >> "$hook" <<'EOF'

# Project addition (outside the beads markers, so `bd hooks install` keeps it).
# Blocks commits with likely PHI, secrets, or data files; see scripts/check_sensitive.py.
python3 "$(git rev-parse --show-toplevel)/scripts/check_sensitive.py" || exit 1
EOF
fi
chmod +x "$hook"
echo "pre-commit: sensitive-data check installed in ${hook#"$root"/}"
