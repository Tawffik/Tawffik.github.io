#!/usr/bin/env python3
"""Who mints the session identifier, and does it change at login?

Two axes, four configurations, one scenario each: an attacker plants an
identifier, the victim logs in, then the attacker presents the planted
identifier.

  python3 fixation_probe.py
"""
import itertools
import uuid

SESSIONS = {}
COUNTER = itertools.count(1)


def mint():
    return 'srv-%d' % next(COUNTER)


def login(mints, rotates, supplied, user):
    """Return the identifier the victim ends up holding."""
    sid = supplied if mints == 'client' and supplied else mint()
    if rotates and mints == 'client' and supplied:
        sid = mint()
    SESSIONS[sid] = user
    return sid


def whoami(sid):
    return SESSIONS.get(sid, 'anonymous')


def scenario(mints, rotates):
    SESSIONS.clear()
    planted = 'attacker-chosen-id'
    victim_sid = login(mints, rotates, planted, 'victim')
    attacker_view = whoami(planted)
    victim_view = whoami(victim_sid)
    return {'mints': mints, 'rotates': rotates, 'planted_accepted': planted in SESSIONS,
            'attacker_sees': attacker_view, 'victim_sees': victim_view,
            'hijacked': attacker_view == 'victim'}


def main():
    print('%-8s %-9s %-9s %-11s %-11s %s' % ('mints', 'rotates', 'planted', 'attacker', 'victim', 'hijacked'))
    rows = [scenario(m, r) for m in ('server', 'client') for r in (True, False)]
    for r in rows:
        print('%-8s %-9s %-9s %-11s %-11s %s'
              % (r['mints'], 'yes' if r['rotates'] else 'no',
                 'accepted' if r['planted_accepted'] else 'ignored',
                 r['attacker_sees'], r['victim_sees'], 'YES' if r['hijacked'] else 'no'))
    print('\n%d of %d configurations let a planted identifier end up authenticated as the victim'
          % (sum(1 for r in rows if r['hijacked']), len(rows)))


if __name__ == '__main__':
    main()
