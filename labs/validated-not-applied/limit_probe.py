#!/usr/bin/env python3
"""A handler that validates one parameter and applies another. The validated
parameter is capped at 100; the applied one is not validated at all.

  python3 limit_probe.py
"""

import json
ROWS = 5000
CAP = 100


def handle(params):
    """Return (validation verdict, rows returned)."""
    limit = params.get('limit')
    per_page = params.get('per_page')
    if limit is not None:
        try:
            if int(limit) > CAP:
                return 'rejected: limit over cap', 0
        except ValueError:
            return 'rejected: limit not a number', 0
    applied = per_page if per_page is not None else (limit or 20)
    try:
        n = int(applied)
    except (TypeError, ValueError):
        n = 20
    return 'accepted', min(n, ROWS)


CASES = [
    {'limit': '10'},
    {'limit': '10', 'per_page': '1000'},
    {'per_page': '1000'},
    {'limit': '5000'},
    {'limit': '5000', 'per_page': '1000'},
]


def main():
    print('%-34s %-30s %s' % ('parameters', 'validation', 'rows returned'))
    for c in CASES:
        verdict, rows = handle(c)
        print('%-34s %-30s %d' % (json.dumps(c, sort_keys=True), verdict, rows))


if __name__ == '__main__':
    main()


