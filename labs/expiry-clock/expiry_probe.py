#!/usr/bin/env python3
"""Two token verifiers. One checks the signature and the issuer; the other also
checks the clock. Four tokens, including one that is expired but correctly
signed, which is the only row that separates them.

  python3 expiry_probe.py
"""
import base64
import hashlib
import hmac
import json
import time

KEY = b'fixture-key'
ISSUER = 'fixture'


def sign(payload):
    body = base64.urlsafe_b64encode(json.dumps(payload, sort_keys=True).encode()).rstrip(b'=')
    mac = hmac.new(KEY, body, hashlib.sha256).digest()
    return body.decode() + '.' + base64.urlsafe_b64encode(mac).rstrip(b'=').decode()


def verify(token, check_clock):
    try:
        body, mac = token.split('.')
    except ValueError:
        return False, 'malformed'
    expected = hmac.new(KEY, body.encode(), hashlib.sha256).digest()
    try:
        given = base64.urlsafe_b64decode(mac + '=' * (-len(mac) % 4))
    except Exception:
        return False, 'malformed mac'
    if not hmac.compare_digest(expected, given):
        return False, 'bad signature'
    payload = json.loads(base64.urlsafe_b64decode(body + '=' * (-len(body) % 4)))
    if payload.get('iss') != ISSUER:
        return False, 'wrong issuer'
    if check_clock and payload.get('exp', 0) < int(time.time()):
        return False, 'expired'
    return True, 'accepted' + ('' if check_clock else ' (clock not checked)')


def main():
    now = int(time.time())
    tokens = {
        'valid, not expired': sign({'iss': ISSUER, 'exp': now + 3600, 'sub': 'alice'}),
        'valid signature, expired an hour ago': sign({'iss': ISSUER, 'exp': now - 3600, 'sub': 'alice'}),
        'valid signature, expired a year ago': sign({'iss': ISSUER, 'exp': now - 365 * 86400, 'sub': 'alice'}),
        'tampered payload': sign({'iss': ISSUER, 'exp': now + 3600, 'sub': 'alice'})[:-2] + 'AA',
    }
    print('%-40s %-24s %s' % ('token', 'signature-only', 'signature+clock'))
    gaps = 0
    for label, tok in tokens.items():
        a, _ = verify(tok, False)
        b, _ = verify(tok, True)
        if a and not b:
            gaps += 1
        print('%-40s %-24s %s' % (label, 'ACCEPT' if a else 'reject', 'ACCEPT' if b else 'reject'))
    print('\n%d of %d tokens are accepted by the verifier that does not read the clock and refused by the one that does'
          % (gaps, len(tokens)))


if __name__ == '__main__':
    main()
