#!/usr/bin/env python3
"""A validator that only inspects bodies it believes are JSON, and a consumer
that parses JSON whatever the header says. Same body, four content types.

  python3 ctype_probe.py
"""
import json

ALLOWED_ACTIONS = {'read'}
BODIES = [
    ('{"action": "read",  "id": 1}', 'read'),
    ('{"action": "delete", "id": 1}', 'delete'),
]
CTYPES = ['application/json', 'text/plain', 'application/x-www-form-urlencoded', 'application/json; charset=utf-7']


def validator_inspects(ctype):
    """The validator's own rule: only bodies declared as JSON are worth parsing."""
    base = ctype.split(';')[0].strip().lower()
    return base == 'application/json'


def consumer_action(body):
    """The consumer's rule: parse JSON, ignore the header."""
    try:
        return json.loads(body).get('action')
    except Exception:
        return None


def main():
    print('%-38s %-10s %-10s %s' % ('content-type', 'validated', 'executed', 'verdict'))
    gaps = 0
    for ctype in CTYPES:
        for body, action in BODIES:
            inspected = validator_inspects(ctype)
            ran = consumer_action(body)
            allowed = ran in ALLOWED_ACTIONS
            if inspected:
                verdict = 'checked and ' + ('allowed' if allowed else 'blocked')
                if not allowed:
                    verdict = 'checked and blocked'
            else:
                verdict = 'NOT CHECKED, executed %s' % ran if ran else 'not checked, no action'
                gaps += 1
            print('%-38s %-10s %-10s %s' % (ctype, 'yes' if inspected else 'no', ran or '-', verdict))
    print('\n%d of %d cells reach the consumer without the validator looking'
          % (gaps, len(CTYPES) * len(BODIES)))


if __name__ == '__main__':
    main()
