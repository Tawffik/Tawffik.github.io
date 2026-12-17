#!/usr/bin/env python3
"""A password reset flow in two builds: one where the token survives its first
use, and one where it is spent.

  python3 reset_probe.py
"""
import time

TOKENS = {}


def issue(user, ttl=900):
    tok = 'tok-%s-%d' % (user, len(TOKENS) + 1)
    TOKENS[tok] = {'user': user, 'exp': int(time.time()) + ttl, 'used': False}
    return tok


def redeem(build, tok, user, now=None):
    """Return (accepted, reason)."""
    now = now or int(time.time())
    rec = TOKENS.get(tok)
    if rec is None:
        return False, 'unknown token'
    if rec['exp'] < now:
        return False, 'expired'
    if rec['user'] != user:
        return False, 'token belongs to another user'
    if build == 'spent' and rec['used']:
        return False, 'token already used'
    rec['used'] = True
    return True, 'password changed'


def scenario(build, name, fn):
    TOKENS.clear()
    return name, build, fn(build)


def run(build):
    out = []

    def first_use(b):
        t = issue('alice')
        return redeem(b, t, 'alice')

    def second_use(b):
        t = issue('alice')
        redeem(b, t, 'alice')
        return redeem(b, t, 'alice')

    def after_change(b):
        t = issue('alice')
        redeem(b, t, 'alice')
        t2 = issue('alice')
        redeem(b, t2, 'alice')
        return redeem(b, t, 'alice')

    def expired(b):
        t = issue('alice', ttl=-60)
        return redeem(b, t, 'alice')

    def other_user(b):
        t = issue('alice')
        return redeem(b, t, 'bob')

    for name, fn in (('first use (control)', first_use), ('second use of the same token', second_use),
                     ('use after the password was changed', after_change),
                     ('expired token', expired), ("another user's token", other_user)):
        ok, why = fn(build)
        out.append((name, ok, why))
    return out


def main():
    print('%-38s %-18s %s' % ('scenario', 'token survives use', 'token is spent'))
    results = {b: dict((n, (ok, why)) for n, ok, why in run(b)) for b in ('survives', 'spent')}
    for name in results['survives']:
        a = results['survives'][name]
        b = results['spent'][name]
        print('%-38s %-18s %s' % (name, 'ACCEPT' if a[0] else 'reject', 'ACCEPT' if b[0] else 'reject'))
    acc_a = sum(1 for v in results['survives'].values() if v[0])
    acc_b = sum(1 for v in results['spent'].values() if v[0])
    print('\nbuild A accepted %d of %d scenarios, build B accepted %d of %d'
          % (acc_a, len(results['survives']), acc_b, len(results['spent'])))


if __name__ == '__main__':
    main()
