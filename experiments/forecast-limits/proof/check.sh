#!/bin/sh
# Run in an empty local proof directory populated by audit.py --lean.
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$1"
test -f Development.lean && test -f Discrete.lean || exit 1
export LEAN_PATH=.
lean --version
modules="Transport Selector Attain Counts WhaleAudit Development Discrete"
if test -e Stress.lean || test -e Retained.lean; then
    modules="$modules Stress Retained"
fi
for module in $modules; do
    case "$module" in
        Development|Discrete|Stress|Retained) ;;
        *) test ! -e "$module.lean" && cp "$here/$module.lean" . || exit 1 ;;
    esac
    lean -j 1 -s 65536 -o "$module.olean" "$module.lean"
done
leanchecker -v $modules
