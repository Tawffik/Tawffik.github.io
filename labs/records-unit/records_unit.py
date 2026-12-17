#!/usr/bin/env python3
"""Count name collisions in a public registry twice: once per row, once per entity.

The SEC's company_tickers.json maps a ticker to a CIK. One registrant can hold
many tickers, so a name collision counted per row is not a collision between
two companies. This script prints both numbers side by side.

  python3 records_unit.py
"""
import collections
import json
import re
import urllib.request

URL = 'https://www.sec.gov/files/company_tickers.json'
UA = 'Zero Track research blog admin@zerotrack.example'
SUFFIX = (r'\b(inc|incorporated|corp|corporation|co|company|ltd|limited|llc|lp|plc|'
          r'holdings?|group|the|sa|nv|ag|trust|fund|partners?|intl|international)\b')


def normalise(title):
    t = title.lower().replace('&', ' and ')
    t = re.sub(r'[^a-z0-9 ]', ' ', t)
    t = re.sub(SUFFIX, ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def main():
    req = urllib.request.Request(URL, headers={'User-Agent': UA})
    rows = list(json.load(urllib.request.urlopen(req, timeout=60)).values())

    per_row = collections.defaultdict(list)
    per_entity = collections.defaultdict(set)
    for r in rows:
        key = normalise(r['title'])
        per_row[key].append(r)
        per_entity[key].add(r['cik_str'])

    entities = {r['cik_str'] for r in rows}
    rows_shared = sum(len(v) for v in per_row.values() if len(v) > 1)
    ent_shared = sum(len(v) for v in per_entity.values() if len(v) > 1)
    tickers_per_cik = collections.Counter(r['cik_str'] for r in rows)

    print('rows (tickers)            %6d' % len(rows))
    print('entities (distinct CIK)   %6d' % len(entities))
    print('CIKs holding >1 ticker    %6d' % sum(1 for v in tickers_per_cik.values() if v > 1))
    print('most tickers on one CIK   %6d' % max(tickers_per_cik.values()))
    print()
    print('shared normalised names, counted per row:    %5d rows    (%.1f%% of rows)'
          % (rows_shared, 100.0 * rows_shared / len(rows)))
    print('shared normalised names, counted per entity: %5d entities (%.1f%% of entities)'
          % (ent_shared, 100.0 * ent_shared / len(entities)))
    print()
    top = sorted(tickers_per_cik.items(), key=lambda kv: -kv[1])[:3]
    title = {r['cik_str']: r['title'] for r in rows}
    for cik, n in top:
        print('  CIK %-8s %-40s %d tickers' % (cik, title[cik][:40], n))


if __name__ == '__main__':
    main()
