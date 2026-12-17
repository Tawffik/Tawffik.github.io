#!/usr/bin/env python3
"""Inventory the deep links an APK declares: which components accept them, from
which schemes, and which of those are reachable from a browser.

  python3 deeplink_scan.py app.apk
"""
import os
import re
import subprocess
import sys
from collections import Counter

from lxml import etree
from androguard.core.apk import APK

AND = '{http://schemas.android.com/apk/res/android}'
COMPONENTS = ('activity', 'activity-alias', 'service', 'receiver', 'provider')


def resource_strings(apk_path):
    """Resolve string resources with aapt2, because a scheme is usually an
    indirection and the manifest only carries the resource id."""
    aapt2 = os.path.join(os.environ.get('ANDROID_HOME', ''), 'build-tools', '34.0.0', 'aapt2')
    if not os.path.exists(aapt2):
        return {}
    out = subprocess.run([aapt2, 'dump', 'resources', apk_path],
                         capture_output=True, text=True).stdout
    mapping = {}
    current = None
    for line in out.splitlines():
        m = re.match(r'\s*resource (0x[0-9a-f]+) string/(\S+)', line)
        if m:
            current = int(m.group(1), 16)
            continue
        if current is not None:
            v = re.match(r'\s*\(\) "(.*)"', line)
            if v:
                mapping[current] = v.group(1)
            current = None
    return mapping


def resolve(value, strings):
    if isinstance(value, str) and value.startswith('@'):
        try:
            return strings.get(int(value[1:], 16), value)
        except ValueError:
            return value
    return value


def scan(path):
    apk = APK(path)
    strings = resource_strings(path)
    root = etree.fromstring(apk.get_android_manifest_axml().get_xml())
    rows = []
    for tag in COMPONENTS:
        for el in root.iter(tag):
            filters = el.findall('intent-filter')
            if not filters:
                continue
            exported = el.get(AND + 'exported')
            permission = el.get(AND + 'permission')
            for f in filters:
                actions = [a.get(AND + 'name') for a in f.findall('action')]
                cats = [c.get(AND + 'name') for c in f.findall('category')]
                schemes = [resolve(d.get(AND + 'scheme'), strings) for d in f.findall('data') if d.get(AND + 'scheme')]
                hosts = [d.get(AND + 'host') for d in f.findall('data') if d.get(AND + 'host')]
                paths = [d.get(AND + 'pathPrefix') or d.get(AND + 'path') for d in f.findall('data')
                         if d.get(AND + 'pathPrefix') or d.get(AND + 'path')]
                browsable = any('BROWSABLE' in (c or '') for c in cats)
                view = any(a == 'android.intent.action.VIEW' for a in actions)
                rows.append({
                    'component': el.get(AND + 'name'), 'kind': tag,
                    'exported': exported if exported is not None else ('implied' if filters else 'no'),
                    'permission': permission, 'schemes': schemes, 'hosts': hosts,
                    'paths': paths, 'browser_reachable': browsable and view,
                })
    return rows


def main():
    apk_package = APK(sys.argv[1]).get_package()
    rows = scan(sys.argv[1])
    print('%-58s %-8s %-9s %-18s %-9s %s' % ('component', 'exported', 'guarded', 'schemes', 'browser', 'paths'))
    for r in rows:
        print('%-58s %-8s %-9s %-18s %-9s %s' % (
            r['component'][-58:], r['exported'], 'yes' if r['permission'] else 'no',
            ','.join(sorted(set(r['schemes']))) or '-',
            'yes' if r['browser_reachable'] else 'no',
            ','.join(sorted(set(p for p in r['paths'] if p)))[:30] or '-'))
    pkg = rows and None
    schemes = Counter(s for r in rows for s in r['schemes'])
    own = sum(1 for r in rows if r['component'].startswith(apk_package))
    print('\n%d components with an intent filter; %d from the app itself, %d from libraries'
          % (len(rows), own, len(rows) - own))
    print('%d browser-reachable; schemes: %s'
          % (sum(1 for r in rows if r['browser_reachable']),
             ', '.join('%s(%d)' % kv for kv in schemes.most_common()) or 'none'))


if __name__ == '__main__':
    main()
