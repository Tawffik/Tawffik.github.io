#!/usr/bin/env python3
"""How stale is a registry row? Fetch each registrant's submissions index and
measure the age of its most recent filing.

  python3 freshness.py --sample 120 --seed 7

Source: data.sec.gov, no key. SEC asks for a descriptive User-Agent and limits
requests to about ten a second; the script sleeps between calls.
"""
import argparse
import json
import random
import time
import urllib.request
from datetime import date, datetime

UA = 'Zero Track research blog admin@zerotrack.example'
TICKERS = 'https://www.sec.gov/files/company_tickers.json'
SUBS = 'https://data.sec.gov/submissions/CIK%010d.json'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sample', type=int, default=120)
    ap.add_argument('--seed', type=int, default=7)
    a = ap.parse_args()

    rows = list(get(TICKERS).values())
    ciks = sorted({r['cik_str'] for r in rows})
    random.Random(a.seed).shuffle(ciks)
    sample = ciks[:a.sample]

    today = date.today()
    out = []
    for cik in sample:
        try:
            d = get(SUBS % int(cik))
        except Exception as e:
            out.append({'cik': cik, 'error': str(e)[:80]})
            time.sleep(0.12)
            continue
        recent = d.get('filings', {}).get('recent', {})
        dates = recent.get('filingDate') or []
        forms = recent.get('form') or []
        if dates:
            latest = datetime.strptime(dates[0], '%Y-%m-%d').date()
            out.append({'cik': cik, 'name': d.get('name'), 'latest': dates[0],
                        'form': forms[0] if forms else None,
                        'age_days': (today - latest).days})
        else:
            out.append({'cik': cik, 'name': d.get('name'), 'latest': None, 'age_days': None})
        time.sleep(0.12)

    ok = [r for r in out if r.get('age_days') is not None]
    ages = sorted(r['age_days'] for r in ok)
    med = ages[len(ages) // 2] if ages else None
    summary = {
        'sample': len(sample), 'fetched': len(ok), 'errors': len(out) - len(ok),
        'median_age_days': med,
        'over_365_days': sum(1 for x in ages if x > 365),
        'over_730_days': sum(1 for x in ages if x > 730),
        'under_30_days': sum(1 for x in ages if x < 30),
        'oldest': ok and max(ok, key=lambda r: r['age_days']),
        'as_of': today.isoformat(),
    }
    json.dump({'summary': summary, 'rows': out}, open('freshness.json', 'w'), indent=1)
    for k, v in summary.items():
        if k != 'oldest':
            print('%-16s %s' % (k, v))
    o = summary.get('oldest')
    if o:
        print('oldest           %s %s last filed %s (%d days)' % (o['cik'], o.get('name'), o['latest'], o['age_days']))


if __name__ == '__main__':
    main()
