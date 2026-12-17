#!/bin/sh
# Render, index, verify, then commit. Nothing is committed unless every step
# before it succeeded, because a post that failed to render once shipped
# without its page while the build error scrolled past.
#
#   ./commit_post.sh md/2026-12-17-slug.md "commit message" '<release entry json>'
set -e
MD="$1"
MSG="$2"
ENTRY="$3"
cd "$(dirname "$0")"

python3 build_post.py "$MD"
if [ -n "$ENTRY" ]; then
    python3 - "$ENTRY" <<'PY'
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
python3 build_index.py > /dev/null
python3 check_manifest.py
cd ..
git add -A
git commit -q -m "$MSG"
echo "committed: $(git log --oneline -1)"
