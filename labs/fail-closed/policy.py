#!/usr/bin/env python3
"""Two builds of the same policy evaluator, differing only in the default.

The vulnerable build answers ALLOW when no rule matches the request. The fixed
build answers DENY. Everything else, including the rule table, is identical.
"""
import json


def evaluate(rules, request, default):
    """Return ALLOW or DENY. `default` is the whole difference between builds."""
    for rule in rules:
        if rule.get('subject') not in (None, request.get('subject')):
            continue
        if rule.get('action') not in (None, request.get('action')):
            continue
        if rule.get('resource') not in (None, request.get('resource')):
            continue
        if rule.get('effect') in ('allow', 'deny'):
            return rule['effect'].upper()
    return default


RULES = [
    {'subject': 'alice', 'action': 'read', 'resource': 'invoice:1', 'effect': 'allow'},
    {'subject': 'bob', 'action': 'read', 'resource': 'invoice:2', 'effect': 'allow'},
    {'subject': 'carol', 'action': 'delete', 'resource': 'invoice:3', 'effect': 'deny'},
]


def cases():
    """Four classes of request, so the counts can be read one class at a time."""
    out = []
    for i in range(50):
        out.append({'class': 'explicit-allow', 'request': {'subject': 'alice', 'action': 'read', 'resource': 'invoice:1'}, 'expected': 'ALLOW'})
        out.append({'class': 'explicit-deny', 'request': {'subject': 'carol', 'action': 'delete', 'resource': 'invoice:3'}, 'expected': 'DENY'})
        out.append({'class': 'no-rule', 'request': {'subject': 'dave', 'action': 'read', 'resource': 'invoice:%d' % (100 + i)}, 'expected': 'DENY'})
        out.append({'class': 'malformed-rule', 'request': {'subject': 'alice', 'action': 'write', 'resource': 'invoice:1'}, 'expected': 'DENY'})
    return out


def run(default):
    counts = {}
    for c in cases():
        got = evaluate(RULES, c['request'], default)
        key = (c['class'], got == c['expected'])
        counts[key] = counts.get(key, 0) + 1
    return counts


if __name__ == '__main__':
    for label, default in (('vulnerable (default ALLOW)', 'ALLOW'), ('fixed (default DENY)', 'DENY')):
        counts = run(default)
        print('== %s' % label)
        for cls in ('explicit-allow', 'explicit-deny', 'no-rule', 'malformed-rule'):
            right = counts.get((cls, True), 0)
            wrong = counts.get((cls, False), 0)
            print('  %-16s expected met %3d   not met %3d' % (cls, right, wrong))
