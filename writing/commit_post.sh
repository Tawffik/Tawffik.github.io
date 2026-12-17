#!/bin/sh
# Render, index, verify, then commit. Nothing is committed unless every step
# before it succeeded, and every refusal leaves its output in .build.log so the
# reason can be read instead of guessed.
#
#   ./commit_post.sh md/2026-12-17-slug.md "commit message" '<release entry json>'
set -e
MD="$1"
MSG="$2"
ENTRY="$3"
LOG=.build.log
cd "$(dirname "$0")"

fail() {
    echo "REFUSED: $1 (see $(pwd)/$LOG)" >&2
    echo "--- last 15 lines of $LOG ---" >&2
    tail -15 "$LOG" >&2
    exit 1
}

: > "$LOG"
python3 build_post.py "$MD" >> "$LOG" 2>&1 || fail "build_post.py failed for $MD"
if [ -n "$ENTRY" ]; then
    python3 - "$ENTRY" <<'PY' >> "$LOG" 2>&1 || fail "manifest append failed"
import json, sys
entry = json.loads(sys.argv[1])
p = 'releases.json'
d = json.load(open(p))
if not any(x['slug'] == entry['slug'] for x in d):
    d.append(entry)
    json.dump(d, open(p, 'w'), indent=1)
print('manifest entries', len(d))
PY
fi
python3 build_index.py >> "$LOG" 2>&1 || fail "build_index.py failed"
python3 check_manifest.py >> "$LOG" 2>&1 || fail "check_manifest.py failed"
cd ..
git add -A
git commit -q -m "$MSG" || fail "git commit failed"
echo "committed: $(git log --oneline -1)"
