#!/usr/bin/env python3
"""An idempotency store keyed on the header alone, not on (key, caller).

  python3 idem_probe.py
"""
STORE = {}


def post(caller, key, amount):
    if key in STORE:
        return 200, STORE[key], 'replayed stored response'
    body = 'transfer %s for %s' % (amount, caller)
    STORE[key] = body
    return 200, body, 'stored'


def main():
    print('%-10s %-10s %-10s %-34s %s' % ('caller', 'key', 'amount', 'response', 'note'))
    cases = [
        ('alice', 'k-1', '100'),
        ('alice', 'k-1', '100'),
        ('bob', 'k-1', '900'),
        ('bob', 'k-2', '900'),
    ]
    for caller, key, amount in cases:
        code, body, note = post(caller, key, amount)
        print('%-10s %-10s %-10s %-34s %s' % (caller, key, amount, body, note))


if __name__ == '__main__':
    main()
