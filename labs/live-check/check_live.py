#!/usr/bin/env python3
"""Compare the manifest to the site that is actually being served.

check_manifest.py proves the local tree is internally consistent. It cannot
see whether the pages exist on the host, so a post can be committed, listed in
releases.json, rendered, fed and mapped, and still be 404 for a reader with
nothing failing. This is the check that closes that gap: it fetches the live
releases.json, fetches every slug in the local manifest, and says which of
three things is true.

  python3 labs/live-check/check_live.py

Exit codes, deliberately distinguishable:
  0  agree          every local slug is served and the two manifests match
  1  disagree       a slug is missing from the host, extra on the host, or 404
                    after the deploy window has passed
  2  could not check  the comparison itself failed: no live manifest, no HTTP
                    status for a slug, unreadable manifest - or a slug is 404
                    but was published inside the deploy window, so the host has
                    not had the chance to serve it yet. Never reported as 0.

Why the window exists: a page pushed eight seconds ago 404s on GitHub Pages and
that is not a fact about the site, it is a fact about the deploy. Reported as
DISAGREE it turns every publish red for a few minutes, and a check that is red
after every publish is a check people learn to ignore.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

DEFAULT_BASE = 'https://tawffik.github.io/writing'

# Ten minutes, because the last pair of posts took eight from push to served
# (2026-12-17: pushed 15:17Z in e432c57, AGREE at 15:29Z). Generous by two
# minutes on the slow side, which is the side to be generous on: being early
# here reports a broken site that is not broken, and being late only delays a
# verdict that the next run gives anyway.
DEPLOY_WINDOW_MINUTES = 10

AGREE, DISAGREE, UNKNOWN = 0, 1, 2


def get(url, method='GET'):
    """Return (status, body, error). status 0 means no HTTP status at all."""
    req = urllib.request.Request(url, method=method,
                                headers={'User-Agent': 'live-check/1'})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read(), ''
    except urllib.error.HTTPError as e:
        return e.code, b'', ''
    except Exception as e:  # DNS, timeout, TLS: no status was obtained
        return 0, b'', '%s: %s' % (type(e).__name__, e)


def published_at(rel_path):
    """Epoch of the commit that last touched a path, or None when git cannot say.

    The commit, not the post's `date` field: that field is a day, and a day
    cannot answer "was this published in the last ten minutes". The commit is
    the moment the page entered the tree, and in this repository a publish is a
    push immediately after the commit."""
    try:
        out = subprocess.run(
            ['git', 'log', '-1', '--format=%ct', '--', rel_path],
            capture_output=True, text=True, timeout=20)
        if out.returncode != 0 or not out.stdout.strip():
            return None
        return int(out.stdout.strip())
    except Exception:
        return None


def classify_slug(status, commit_epoch, now, window_minutes=DEPLOY_WINDOW_MINUTES):
    """One slug's verdict: 'ok', 'pending' (inside the deploy window) or 'unserved'.

    Pure, so the three outcomes can be proved without a host to be wrong about."""
    if status == 200:
        return 'ok'
    if commit_epoch is not None and (now - commit_epoch) < window_minutes * 60:
        return 'pending'
    return 'unserved'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', default='writing/releases.json')
    ap.add_argument('--base', default=DEFAULT_BASE)
    ap.add_argument('--window-minutes', type=int, default=DEPLOY_WINDOW_MINUTES,
                    help='a 404 for a page published more recently than this is '
                         'UNKNOWN (deploy pending), not DISAGREE')
    args = ap.parse_args()

    try:
        local = [e['slug'] for e in json.load(open(args.manifest))]
    except Exception as e:
        print('UNKNOWN: cannot read local manifest %s: %s' % (args.manifest, e))
        return UNKNOWN
    if not local:
        print('UNKNOWN: local manifest %s lists no slugs, nothing to compare'
              % args.manifest)
        return UNKNOWN

    code, body, err = get(args.base + '/releases.json')
    if code != 200:
        print('UNKNOWN: could not read %s/releases.json (status %s) %s'
              % (args.base, code, err))
        return UNKNOWN
    try:
        live = [e['slug'] for e in json.loads(body)]
    except Exception as e:
        print('UNKNOWN: live releases.json did not parse: %s' % e)
        return UNKNOWN
    if not live:
        print('UNKNOWN: live releases.json lists no slugs, nothing to compare')
        return UNKNOWN

    missing = [s for s in local if s not in live]
    extra = [s for s in live if s not in local]

    unserved = []   # a definite negative: the host answered and said no
    pending = []    # 404 inside the deploy window: the host has not caught up
    unknown = []    # no verdict available for this slug
    now = time.time()
    for s in local:
        c, _, e = get('%s/%s/' % (args.base, s), method='HEAD')
        if c not in (200, 404, 410):
            unknown.append((s, c, e))
            continue
        when = published_at(os.path.join('writing', s, 'index.html'))
        verdict = classify_slug(c, when, now, args.window_minutes)
        if verdict == 'unserved':
            unserved.append((s, c, when))
        elif verdict == 'pending':
            pending.append((s, c, when))

    print('manifest %d | live manifest %d | missing from live %d | '
          'live but not local %d | local slugs not served %d | '
          'slugs with no verdict %d | inside the deploy window %d'
          % (len(local), len(live), len(missing), len(extra), len(unserved),
             len(unknown), len(pending)))
    for s in missing:
        print('  missing from live: %s' % s)
    for s in extra:
        print('  live but not in local manifest: %s' % s)
    for s, c, when in unserved:
        age = ('published %d min ago' % ((now - when) // 60)) if when else 'publish time unknown'
        print('  not served: %s -> %s (%s)' % (s, c, age))
    for s, c, when in pending:
        print('  deploy pending: %s -> %s (%d min old, window %d)'
              % (s, c, (now - when) // 60, args.window_minutes))
    for s, c, e in unknown:
        print('  no verdict: %s -> status %s %s' % (s, c, e))

    if unknown:
        print('UNKNOWN: %d slugs produced no verdict, so this run cannot say '
              'the site agrees with the manifest' % len(unknown))
        return UNKNOWN
    if missing or extra or unserved:
        print('DISAGREE: the manifest and the host do not describe the same site')
        return DISAGREE
    if pending:
        print('UNKNOWN: %d slug(s) 404 but were published inside the %d-minute '
              'deploy window, so the host has not had the chance to serve them'
              % (len(pending), args.window_minutes))
        return UNKNOWN
    print('AGREE: all %d slugs in the manifest are served by the host' % len(local))
    return AGREE


if __name__ == '__main__':
    sys.exit(main())
