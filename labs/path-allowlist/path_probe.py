#!/usr/bin/env python3
"""Do the deny rule and the router agree about what a path is?

A gate that denies anything whose path starts with /admin, and an origin whose
router is lenient: it lowercases, strips trailing slashes, collapses duplicate
slashes and decodes percent escapes before routing. Every variant below is the
same resource to the router and a different string to the gate.

  python3 path_probe.py
"""
import re

DENY_PREFIX = '/admin'


def gate_allows(raw):
    """The deny rule, written the way deny rules usually are: a prefix test on
    the raw request path."""
    return not raw.lower().startswith(DENY_PREFIX)


def router_target(raw):
    """What the origin actually serves, after its own normalisation."""
    p = raw.split('?', 1)[0]
    p = re.sub(r'%([0-9a-fA-F]{2})', lambda m: chr(int(m.group(1), 16)), p)
    p = p.replace('//', '/')
    p = p.rstrip('/')
    p = p.lower()
    if p.endswith('/admin') or p == '/admin':
        return 'admin-handler'
    return 'public-handler'


VARIANTS = [
    '/admin',
    '/ADMIN',
    '/Admin',
    '/admin/',
    '/admin//',
    '//admin',
    '/%61dmin',
    '/a%64min',
    '/admin%2f',
    '/./admin',
    '/public/../admin',
    '/admin;.css',
    '/admin%00.css',
    '/public/%2e%2e/admin',
    '/%2e/admin',
]


def main():
    print('%-22s %-10s %-14s %s' % ('request path', 'gate', 'router', 'verdict'))
    reached = allowed = 0
    for v in VARIANTS:
        a = gate_allows(v)
        target = router_target(v)
        bypass = a and target == 'admin-handler'
        allowed += 1 if a else 0
        reached += 1 if target == 'admin-handler' else 0
        print('%-22s %-10s %-14s %s' % (v, 'ALLOW' if a else 'DENY', target,
                                        'BYPASS' if bypass else ('blocked' if not a else 'public')))
    print('\n%d variants: gate allowed %d, router served the admin handler for %d, bypass %d'
          % (len(VARIANTS), allowed, reached, sum(1 for v in VARIANTS if gate_allows(v) and router_target(v) == 'admin-handler')))


if __name__ == '__main__':
    main()
