#!/usr/bin/env python3
"""A pagination cursor that carries the query it was issued for and is signed
over it, but is not required to match the query it is used with.

  python3 cursor_probe.py
"""
import hashlib
import hmac
import time

KEY = b'fixture-key'
ROWS = {
    'public': ['pub-1', 'pub-2', 'pub-3', 'pub-4'],
    'private': ['PRIVATE-1', 'PRIVATE-2', 'PRIVATE-3', 'PRIVATE-4'],
}


def _sig(query, offset, exp):
    msg = ('%s|%d|%d' % (query, offset, exp)).encode()
    return hmac.new(KEY, msg, hashlib.sha256).hexdigest()[:24]


def make_cursor(query, offset, exp):
    return '%s.%d.%d.%s' % (query, offset, exp, _sig(query, offset, exp))


def check_cursor(cursor, requested_query, now, bind_query):
    try:
        issued, offset_s, exp_s, sig = cursor.split('.')
        offset, exp = int(offset_s), int(exp_s)
    except ValueError:
        return None, 'malformed'
    if exp < now:
        return None, 'expired'
    if not hmac.compare_digest(_sig(issued, offset, exp), sig):
        return None, 'bad signature'
    if bind_query and issued != requested_query:
        return None, 'cursor was issued for %s' % issued
    return offset, 'accepted (issued for %s)' % issued


def page(requested_query, cursor, now, bind_query):
    offset, why = check_cursor(cursor, requested_query, now, bind_query) if cursor else (0, 'no cursor')
    if offset is None:
        return 400, why, []
    return 200, why, ROWS.get(requested_query, [])[offset:offset + 2]


def main():
    now = int(time.time())
    honest = make_cursor('public', 2, now)
    expired = make_cursor('public', 2, now - 60)
    cases = [
        ('public page 3 with its own cursor', 'public', honest),
        ('private page 3 reusing the public cursor', 'private', honest),
        ('private page 3, no cursor', 'private', None),
        ('tampered cursor', 'public', make_cursor('public', 2, now)[:-4] + 'ffff'),
        ('expired cursor', 'public', expired),
    ]
    for bind in (False, True):
        print('cursor bound to its query: %s' % ('yes' if bind else 'no'))
        print('%-46s %-4s %-34s %s' % ('request', 'code', 'cursor check', 'rows'))
        for label, query, cur in cases:
            code, why, rows = page(query, cur, now, bind)
            print('%-46s %-4s %-34s %s' % (label, code, why, ','.join(rows) or '-'))
        print()


if __name__ == '__main__':
    main()
