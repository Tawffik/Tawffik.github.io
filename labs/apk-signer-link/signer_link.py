#!/usr/bin/env python3
"""Group APKs by signing certificate, because the package name is chosen by
whoever built the file and the certificate is not.

  python3 signer_link.py *.apk

Runs `apksigner verify --print-certs` on each file and prints one row per
package, then groups by the SHA-256 of Signer #1.
"""
import re
import subprocess
import sys
import os

SHA = re.compile(r'Signer #1 certificate SHA-256 digest: ([0-9a-f]{64})')
PKG = re.compile(r'package: name=\'([^\']+)\' versionCode=\'(\d+)\'')


def badging(apk, aapt2):
    try:
        out = subprocess.run([aapt2, 'dump', 'badging', apk],
                             capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return ('?', '?')
    m = PKG.search(out)
    return (m.group(1), m.group(2)) if m else ('?', '?')


def main():
    aapt2 = sys.argv[1]
    apks = sys.argv[2:]
    rows = []
    for apk in apks:
        pkg, vc = badging(apk, aapt2)
        cert = subprocess.run(['apksigner', 'verify', '--print-certs', apk],
                              capture_output=True, text=True).stdout
        m = SHA.search(cert)
        v = subprocess.run(['apksigner', 'verify', '--verbose', apk],
                           capture_output=True, text=True).stdout
        schemes = [s for s in ('v1', 'v2', 'v3') if re.search(r'Verified using %s scheme.*: true' % s, v)]
        rows.append({'apk': os.path.basename(apk), 'package': pkg, 'versionCode': vc,
                     'signer_sha256': m.group(1) if m else None,
                     'schemes': ','.join(schemes) or 'none',
                     'bytes': os.path.getsize(apk)})
    groups = {}
    for r in rows:
        groups.setdefault(r['signer_sha256'], []).append(r)
    for r in rows:
        print('%-40s %-8s %s %s' % (r['package'], r['versionCode'],
                                    (r['signer_sha256'] or '?')[:16], r['schemes']))
    print('\n%d packages, %d distinct signers' % (len(rows), len(groups)))
    for sha, members in groups.items():
        if len(members) > 1:
            print('shared signer %s: %s' % (sha[:16], ', '.join(m['package'] for m in members)))


if __name__ == '__main__':
    main()
