#!/usr/bin/env python3
"""How long a CVE waits before a feed calls it exploited.

Two public sources, no keys, no target:
  - the CISA KEV catalog (one JSON file, every entry has a dateAdded)
  - the CVE.org record API (every entry has datePublished)

For a sample of KEV additions it reports the lag between the two dates, in days,
for two windows a year apart. The point is that the number is not a constant:
the same feed gave a median lag of 175 days for one week of additions and 13
days for a week a year earlier.

  python3 measure.py --sample 30

Standard library only. Be polite: it sleeps between API calls.
"""
import argparse
import datetime
import json
import statistics
import time
import urllib.request

KEV = 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'
CVE = 'https://cveawg.mitre.org/api/cve/'


def fetch_json(url, timeout=20):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.load(r)


def published(cve, timeout=15):
    try:
        d = fetch_json(CVE + cve, timeout)
        p = d.get('cveMetadata', {}).get('datePublished')
        return p[:10] if p else None
    except Exception:
        return None


def window(rows, n, end_offset_days=0):
    """The last n additions, or the last n additions before a cut a year back."""
    end = datetime.date.fromisoformat(rows[-1][1]) - datetime.timedelta(days=end_offset_days)
    cut = end.isoformat()
    return [r for r in rows if r[1] <= cut][-n:]


def lags(sample, sleep=0.1):
    out = []
    for cve, added in sample:
        p = published(cve)
        time.sleep(sleep)
        if not p:
            continue
        out.append({'cve': cve, 'added': added, 'published': p,
                    'lag_days': (datetime.date.fromisoformat(added) - datetime.date.fromisoformat(p)).days})
    return out


def stats(xs):
    v = sorted(x['lag_days'] for x in xs)
    n = len(v)
    if not n:
        return {'n': 0}
    return {'n': n, 'median': statistics.median(v), 'p90': v[int(0.9 * (n - 1))],
            'min': v[0], 'max': v[-1],
            'within_7': sum(1 for x in v if x <= 7), 'within_30': sum(1 for x in v if x <= 30),
            'within_90': sum(1 for x in v if x <= 90), 'within_365': sum(1 for x in v if x <= 365),
            'negative': sum(1 for x in v if x < 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sample', type=int, default=30)
    ap.add_argument('--out', default='result.json')
    a = ap.parse_args()
    K = fetch_json(KEV)
    rows = sorted([(v['cveID'], v['dateAdded'][:10]) for v in K['vulnerabilities'] if v.get('dateAdded')],
                  key=lambda r: r[1])
    recent = rows[-a.sample:]
    control = window(rows, a.sample, end_offset_days=365)
    A, B = lags(recent), lags(control)
    out = {'kev_version': K.get('catalogVersion'), 'kev_count': len(rows),
           'recent_window': [recent[0][1], recent[-1][1]],
           'control_window': [control[0][1], control[-1][1]],
           'recent': A, 'control': B,
           'stats': {'recent': stats(A), 'control': stats(B)}}
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps(out['stats'], indent=1))


if __name__ == '__main__':
    main()
