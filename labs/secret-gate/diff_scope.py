#!/usr/bin/env python3
"""The same scanner, two denominators: every line in the tree, and only the
lines a change adds.

  python3 diff_scope.py

Tree scope walks every UTF-8 text file under 200KB (git excluded).
Diff scope reads `git log -p --unified=0 --no-merges` for the same repositories
and scans only the added lines, one commit at a time.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import scan  # noqa: E402

# The six estate repositories are single-commit imports, so their diff scope is
# their tree scope. The blog repository has 164 commits and is the only one here
# where the two denominators differ.
REPOS = ['/tmp/repos/ARTEX', '/tmp/repos/BugBountyCI', '/tmp/repos/zero-track-harness-public',
         '/tmp/repos/web-security-lab', '/tmp/repos/finding-checker',
         '/tmp/repos/Agentic-Bug-Hunter-claim-grounding', '/tmp/site']
DIFF_REPOS = ['/tmp/site']
COMMITS_PER_REPO = 200
COMMIT_RE = re.compile(r'^commit [0-9a-f]{40}')


def tree_scope():
    files = hits = with_hit = 0
    for root in REPOS:
        for dp, dn, fn in os.walk(root):
            if '/.git' in dp:
                continue
            for f in fn:
                p = os.path.join(dp, f)
                try:
                    if os.path.getsize(p) > 200000:
                        continue
                    t = open(p, encoding='utf-8', errors='strict').read()
                except Exception:
                    continue
                files += 1
                n = len(scan(t))
                hits += n
                with_hit += 1 if n else 0
    return {'files': files, 'hits': hits, 'files_with_hit': with_hit}


def diff_scope():
    commits = added_lines = hits = commits_with_hit = 0
    code_lines = code_hits = code_commits_with_hit = 0
    DOC = ('.md', '.log', '.txt', '.json', '.rst', '.html')
    per_repo = {}
    for root in DIFF_REPOS:
        try:
            out = subprocess.run(['git', '-C', root, 'log', '-p', '--unified=0', '--no-merges',
                                  '-n', str(COMMITS_PER_REPO), '--format=commit %H'],
                                 capture_output=True, text=True, timeout=600).stdout
        except Exception:
            continue
        c = a = h = cw = 0
        buf = []
        code_buf = []
        cur = ''
        in_commit = False

        def flush():
            nonlocal c, a, h, cw, code_lines, code_hits, code_commits_with_hit
            if not in_commit:
                return
            c += 1
            n = len(scan('\n'.join(buf)))
            a += len(buf)
            h += n
            cw += 1 if n else 0
            if code_buf:
                cn = len(scan('\n'.join(code_buf)))
                code_lines += len(code_buf)
                code_hits += cn
                code_commits_with_hit += 1 if cn else 0

        for line in out.split('\n'):
            if COMMIT_RE.match(line):
                flush()
                buf = []
                code_buf = []
                cur = ''
                in_commit = True
            elif line.startswith('+++ b/'):
                cur = line[6:].strip()
            elif line.startswith('+') and not line.startswith('+++'):
                body = line[1:]
                buf.append(body)
                if not cur.lower().endswith(DOC):
                    code_buf.append(body)
        flush()
        commits += c
        added_lines += a
        hits += h
        commits_with_hit += cw
        per_repo[os.path.basename(root)] = {'commits': c, 'added_lines': a, 'hits': h, 'commits_with_hit': cw}
    return {'commits': commits, 'added_lines': added_lines, 'hits': hits,
            'commits_with_hit': commits_with_hit,
            'code_added_lines': code_lines, 'code_hits': code_hits,
            'code_commits_with_hit': code_commits_with_hit, 'per_repo': per_repo}


if __name__ == '__main__':
    t = tree_scope()
    d = diff_scope()
    t['hits_per_file'] = round(t['hits'] / t['files'], 1)
    t['share_files_with_hit'] = round(100.0 * t['files_with_hit'] / t['files'], 1)
    d['hits_per_1000_added_lines'] = round(1000.0 * d['hits'] / d['added_lines'], 1) if d['added_lines'] else None
    d['share_commits_with_hit'] = round(100.0 * d['commits_with_hit'] / d['commits'], 1) if d['commits'] else None
    d['code_hits_per_1000_added_lines'] = round(1000.0 * d['code_hits'] / d['code_added_lines'], 1) if d['code_added_lines'] else None
    d['code_share_commits_with_hit'] = round(100.0 * d['code_commits_with_hit'] / d['commits'], 1) if d['commits'] else None
    print(json.dumps({'tree': t, 'diff': d}, indent=1))
    json.dump({'tree': t, 'diff': d}, open('scope.json', 'w'), indent=1)
