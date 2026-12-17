#!/usr/bin/env python3
"""Which Set-Cookie variants a browser stores, and where it will send them.

The verdicts are computed from the cookie rules rather than guessed:
  - SameSite=None requires Secure, or the browser drops the cookie.
  - A cookie with no SameSite attribute is treated as Lax by current browsers.
  - Domain=.example.test is sent to every subdomain of example.test.
  - Path=/admin scopes the cookie to that path and its children.

  python3 cookie_probe.py
"""
CASES = [
    {'label': 'no attribute', 'cookie': 'sid=1; Path=/'},
    {'label': 'SameSite=None, no Secure', 'cookie': 'sid=1; Path=/; SameSite=None'},
    {'label': 'SameSite=None, Secure', 'cookie': 'sid=1; Path=/; SameSite=None; Secure'},
    {'label': 'SameSite=Lax', 'cookie': 'sid=1; Path=/; SameSite=Lax'},
    {'label': 'SameSite=Strict', 'cookie': 'sid=1; Path=/; SameSite=Strict'},
    {'label': 'Domain=.example.test', 'cookie': 'sid=1; Path=/; Domain=.example.test'},
    {'label': 'Path=/admin', 'cookie': 'sid=1; Path=/admin'},
]


def parse(cookie):
    parts = [p.strip() for p in cookie.split(';')]
    attrs = {}
    for p in parts[1:]:
        if '=' in p:
            k, v = p.split('=', 1)
            attrs[k.lower()] = v
        else:
            attrs[p.lower()] = True
    return attrs


def stored(cookie):
    a = parse(cookie)
    if a.get('samesite', '').lower() == 'none' and 'secure' not in a:
        return False, 'SameSite=None without Secure is rejected'
    return True, 'stored'


def sent_cross_site(cookie):
    a = parse(cookie)
    ss = a.get('samesite', '').lower()
    if not ss:
        ss = 'lax'
    if ss == 'none':
        return True, 'SameSite=None: sent on cross-site requests'
    if ss == 'lax':
        return False, 'Lax: not sent on cross-site subrequests or POST'
    return False, 'Strict: not sent on any cross-site request'


def sent_to_sibling(cookie):
    a = parse(cookie)
    if a.get('domain'):
        return True, 'Domain=%s covers every subdomain' % a['domain']
    return False, 'host-only cookie'


def sent_on_path(cookie, path):
    a = parse(cookie)
    scope = a.get('path', '/')
    return path == scope or path.startswith(scope.rstrip('/') + '/'), 'Path=%s' % scope


def main():
    print('%-26s %-8s %-12s %-12s %s' % ('variant', 'stored', 'cross-site', 'sibling', 'sent to /admin'))
    for c in CASES:
        st, _ = stored(c['cookie'])
        if not st:
            print('%-26s %-8s %-12s %-12s %s' % (c['label'], 'DROPPED', '-', '-', '-'))
            continue
        cs, _ = sent_cross_site(c['cookie'])
        sib, _ = sent_to_sibling(c['cookie'])
        onpath, _ = sent_on_path(c['cookie'], '/admin')
        print('%-26s %-8s %-12s %-12s %s' % (c['label'], 'yes',
                                              'YES' if cs else 'no',
                                              'YES' if sib else 'no',
                                              'yes' if onpath else 'no'))
    print()
    for c in CASES:
        st, why = stored(c['cookie'])
        if not st:
            print('%-26s %s' % (c['label'], why))


if __name__ == '__main__':
    main()
