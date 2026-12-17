#!/usr/bin/env python3
"""A validator that reads the declared length and inspects only that many bytes,
and a consumer that parses the whole body.

  python3 length_probe.py
"""
BODIES = [
    ('action=read&id=1', 17, 'declared length covers the whole body'),
    ('action=read&id=1&action=delete&id=2', 17, 'declared length covers only the first request'),
    ('action=read&id=1', 40, 'declared length is longer than the body'),
]


def validator(text, declared):
    """The check: trust the declared length, look at that slice."""
    return text[:declared]


def consumer(text):
    """The consumer: parse every pair in the body."""
    return [p.split('=')[1] for p in text.split('&') if p.startswith('action=')]


def main():
    print('%-52s %-10s %-22s %s' % ('body', 'declared', 'validator saw', 'consumer did'))
    gaps = 0
    for text, declared, label in BODIES:
        seen = validator(text, declared)
        actions = consumer(text)
        hidden = [a for a in actions if 'action=' + a not in seen]
        gaps += 1 if hidden else 0
        print('%-52s %-10d %-22s %s' % (text, declared, seen, ','.join(actions)))
        if hidden:
            print('%-52s %-10s %-22s %s' % ('', '', 'MISSED', ','.join(hidden)))
    print('\n%d of %d bodies carry an action the validator never inspected' % (gaps, len(BODIES)))


if __name__ == '__main__':
    main()
