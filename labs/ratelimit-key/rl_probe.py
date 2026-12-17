#!/usr/bin/env python3
"""A rate limiter that keys on a header the client chooses, and the same
limiter keyed on the socket address. Same cap, same client, one difference.

  python3 rl_probe.py
"""
CAP = 20
WINDOW = 'fixed test window'


def run(key_mode, requests, rotate_every):
    """Return how many requests were allowed and how many distinct keys used."""
    counts = {}
    allowed = 0
    keys = set()
    for i in range(requests):
        if key_mode == 'header':
            key = 'client-%d' % (i // rotate_every)
        else:
            key = 'socket-address'
        keys.add(key)
        counts[key] = counts.get(key, 0) + 1
        if counts[key] <= CAP:
            allowed += 1
    return allowed, len(keys)


def main():
    requests = 200
    print('cap %d per key per %s, %d requests sent' % (CAP, WINDOW, requests))
    print('%-28s %-10s %-12s %s' % ('limiter key', 'rotation', 'allowed', 'distinct keys'))
    for mode in ('header', 'socket'):
        for rotate in (10 ** 6, 10):
            allowed, keys = run(mode, requests, rotate)
            label = 'none' if rotate > requests else 'every %d' % rotate
            print('%-28s %-10s %-12s %d' % (mode, label, allowed, keys))
    print()
    print('intended cap for one client: %d of %d requests' % (CAP, requests))


if __name__ == '__main__':
    main()
