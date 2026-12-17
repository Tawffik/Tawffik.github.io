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
  2  could not check  the comparison itself failed: no live manifest, no HTTP
                    status for a slug, unreadable manifest. Never reported as 0.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request

DEFAULT_BASE = 'https://tawffik.github.io/writing'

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', default='writing/releases.json')
    ap.add_argument('--base', default=DEFAULT_BASE)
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
    unknown = []    # no verdict available for this slug
    for s in local:
        c, _, e = get('%s/%s/' % (args.base, s), method='HEAD')
        if c == 200:
            continue
        if c in (404, 410):
            unserved.append((s, c))
        else:
            unknown.append((s, c, e))

    print('manifest %d | live manifest %d | missing from live %d | '
          'live but not local %d | local slugs not served %d | '
          'slugs with no verdict %d'
          % (len(local), len(live), len(missing), len(extra), len(unserved),
             len(unknown)))
    for s in missing:
        print('  missing from live: %s' % s)
    for s in extra:
        print('  live but not in local manifest: %s' % s)
    for s, c in unserved:
        print('  not served: %s -> %s' % (s, c))
    for s, c, e in unknown:
        print('  no verdict: %s -> status %s %s' % (s, c, e))

    if unknown:
        print('UNKNOWN: %d slugs produced no verdict, so this run cannot say '
              'the site agrees with the manifest' % len(unknown))
        return UNKNOWN
    if missing or extra or unserved:
        print('DISAGREE: the manifest and the host do not describe the same site')
        return DISAGREE
    print('AGREE: all %d slugs in the manifest are served by the host' % len(local))
    return AGREE


if __name__ == '__main__':
    sys.exit(main())
