#!/usr/bin/env python3
"""A URL signature that covers the path, and a handler that serves the object
named by a query parameter.

  python3 sign_probe.py
"""
import hashlib
import hmac
import time

KEY = b'fixture-key'
FILES = {'report.pdf': b'public report', 'secret.pdf': b'confidential canary'}


def sign(path, exp):
    msg = ('%s|%d' % (path, exp)).encode()
    return hmac.new(KEY, msg, hashlib.sha256).hexdigest()[:32]


def verify_path_signature(path, exp, sig, now):
    """The check: does the signature match this path and this expiry?"""
    if exp < now:
        return False, 'expired'
    expected = sign(path, exp)
    if not hmac.compare_digest(expected, sig):
        return False, 'bad signature'
    return True, 'signature valid for %s' % path


def handler(path, params, sig, exp, now):
    """The handler: verify, then serve whatever the file parameter names."""
    ok, why = verify_path_signature(path, exp, sig, now)
    if not ok:
        return 403, why, None
    name = params.get('file') or path.rstrip('/').rsplit('/', 1)[-1]
    body = FILES.get(name)
    if body is None:
        return 404, 'no such file', None
    return 200, why, body


def main():
    now = int(time.time())
    exp = now + 3600
    sig = sign('/download/report.pdf', exp)
    cases = [
        ('honest request', '/download/report.pdf', {}, sig, exp),
        ('same signature, file parameter', '/download/report.pdf', {'file': 'secret.pdf'}, sig, exp),
        ('tampered path', '/download/secret.pdf', {}, sig, exp),
        ('expired', '/download/report.pdf', {}, sign('/download/report.pdf', now - 60), now - 60),
    ]
    print('%-32s %-5s %-42s %s' % ('request', 'code', 'verifier said', 'body served'))
    leaked = 0
    for label, path, params, s, e in cases:
        code, why, body = handler(path, params, s, e, now)
        if body and b'canary' in body:
            leaked += 1
        print('%-32s %-5s %-42s %s' % (label, code, why, (body or b'').decode()[:40] or '-'))
    print('\n%d of %d requests served the confidential object' % (leaked, len(cases)))


if __name__ == '__main__':
    main()
