#!/usr/bin/env python3
"""A secret scanner with two rules, run against a corpus with planted secrets
and deliberate bait, so the number that matters is the false-positive rate.

  python3 gate.py

Rules:
  1. a known key prefix (AKIA, ghp_, xoxb-, sk-, glpat-, AIza)
  2. a high-entropy token of length >= 20 drawn from one alphabet

Bait is the interesting half: hex digests, UUIDs, base64 of ordinary text and
documentation placeholders all look like secrets to rule 2 and are not.
"""
import argparse
import hashlib
import math
import random
import re

PREFIX = re.compile(r'\b(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|xoxb-[A-Za-z0-9-]{20,}|sk-[A-Za-z0-9]{20,}|glpat-[A-Za-z0-9_-]{20}|AIza[0-9A-Za-z_-]{35})\b')
TOKEN = re.compile(r'\b[A-Za-z0-9+/=_-]{20,}\b')
PLACEHOLDER = re.compile(r'(x{6,}|X{6,}|\.\.\.|REDACTED|EXAMPLE|placeholder|your[_-]?key)', re.I)
HEX = re.compile(r'^[0-9a-f]{32,}$')
UUIDLIKE = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{8}-[0-9a-f]{8}-[0-9a-f]{8}$')


def entropy(s):
    if not s:
        return 0.0
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    return -sum((c / len(s)) * math.log2(c / len(s)) for c in counts.values())


def scan(text):
    hits = []
    for m in PREFIX.finditer(text):
        if PLACEHOLDER.search(m.group(0)):
            continue
        hits.append(('prefix', m.group(0)[:12]))
    for m in TOKEN.finditer(text):
        tok = m.group(0)
        if PREFIX.fullmatch(tok) or PLACEHOLDER.search(tok):
            continue
        bare = re.sub(r'^(sha1|sha256|sha384|sha512|md5|sha3-\d+)-', '', tok)
        if HEX.match(bare) or UUIDLIKE.match(bare):
            continue
        if entropy(tok) >= 3.6:
            hits.append(('entropy', tok[:12]))
    return hits


def corpus(seed=3):
    rng = random.Random(seed)
    files = []
    for i in range(100):   # planted: a real-shaped secret
        kind = i % 5
        if kind == 0:
            body = 'aws_access_key_id = "AKIA%s"\n' % ''.join(rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ234567') for _ in range(16))
        elif kind == 1:
            body = 'token = "ghp_%s"\n' % ''.join(rng.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(36))
        elif kind == 2:
            body = 'slack = "xoxb-%s"\n' % '-'.join(''.join(rng.choice('0123456789abcdef') for _ in range(12)) for _ in range(3))
        elif kind == 3:
            body = 'stripe = "sk-%s"\n' % ''.join(rng.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(28))
        else:
            body = 'gcp = "AIza%s"\n' % ''.join(rng.choice('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-') for _ in range(35))
        files.append({'name': 'planted_%03d.env' % i, 'secret': True, 'text': body})
    for i in range(100):   # bait: looks like a secret, is not
        kind = i % 5
        if kind == 0:
            body = 'integrity = "sha512-%s"\n' % hashlib.sha512(str(i).encode()).hexdigest()
        elif kind == 1:
            body = 'request_id = "%s"\n' % '-'.join(''.join(rng.choice('0123456789abcdef') for _ in range(8)) for _ in range(4))
        elif kind == 2:
            body = 'note = "%s"\n' % ('the quick brown fox jumps over the lazy dog again')
        elif kind == 3:
            body = 'aws_access_key_id = "AKIAXXXXXXXXXXXXXXXX"\n'
        else:
            body = 'asset = "%s"\n' % ''.join(rng.choice('abcdef0123456789') for _ in range(40))
        files.append({'name': 'bait_%03d.txt' % i, 'secret': False, 'text': body})
    for i in range(100):   # ordinary code, no secret
        files.append({'name': 'plain_%03d.py' % i, 'secret': False,
                      'text': 'def f%d(x):\n    return x * %d + len(str(x))\n' % (i, i + 1)})
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=3, help='corpus generator seed')
    a = ap.parse_args()
    files = corpus(a.seed)
    tp = fn = fp = tn = 0
    examples = []
    for f in files:
        hit = bool(scan(f['text']))
        if f['secret'] and hit:
            tp += 1
        elif f['secret']:
            fn += 1
            examples.append(('MISSED', f['name'], f['text'].strip()[:60]))
        elif hit:
            fp += 1
            examples.append(('FALSE-POSITIVE', f['name'], f['text'].strip()[:60]))
        else:
            tn += 1
    print('corpus seed      %d' % a.seed)
    print('files            %d (100 planted, 200 clean of which 100 are bait)' % len(files))
    print('detected         %d of %d planted  (%.0f%%)' % (tp, tp + fn, 100.0 * tp / (tp + fn)))
    print('false positives  %d of %d clean    (%.1f%%)' % (fp, fp + tn, 100.0 * fp / (fp + tn)))
    print()
    for kind, name, text in examples[:10]:
        print('  %-15s %-18s %s' % (kind, name, text))


if __name__ == '__main__':
    main()
