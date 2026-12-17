#!/usr/bin/env python3
"""Which components leave their exposure to the targetSdk default?

A component with an intent-filter and no android:exported attribute is
exported on targetSdk 30 and below, and not exported from 31 on. The same
manifest therefore describes two different apps depending on a build number
that appears nowhere in the component list.

  python3 exported_scan.py app.apk
"""
import sys

from androguard.core.apk import APK

AND = '{http://schemas.android.com/apk/res/android}'
KINDS = ('activity', 'activity-alias', 'service', 'receiver', 'provider')


def kind_of(tag):
    for k in KINDS:
        if tag.endswith('}' + k) or tag == k:
            return k
    return None


def scan(path):
    apk = APK(path)
    root = apk.get_android_manifest_xml()
    target = apk.get_target_sdk_version()
    rows = []
    for el in root.iter():
        k = kind_of(el.tag)
        if not k:
            continue
        has_if = any(kind_of(c.tag) is None and c.tag.endswith('intent-filter')
                     for c in el)
        exp = el.get(AND + 'exported')
        perm = el.get(AND + 'permission')
        name = (el.get(AND + 'name') or '').split('.')[-1]
        rows.append({'kind': k, 'name': name, 'filter': has_if,
                     'exported': exp, 'permission': perm})
    return target, rows


def summarize(target, rows):
    if_filter = [r for r in rows if r['filter']]
    silent = [r for r in if_filter if r['exported'] is None]
    open_true = [r for r in rows if r['exported'] == 'true']
    unguarded = [r for r in open_true if not r['permission']]
    return {
        'target': target,
        'components': len(rows),
        'with_filter': len(if_filter),
        'silent': len(silent),
        'exported_true': len(open_true),
        'exported_true_no_permission': len(unguarded),
    }


if __name__ == '__main__':
    target, rows = scan(sys.argv[1])
    s = summarize(target, rows)
    print('targetSdk %s | components %d | with filter %d | no exported attr %d | '
          'exported=true %d | of those unguarded %d'
          % (s['target'], s['components'], s['with_filter'], s['silent'],
             s['exported_true'], s['exported_true_no_permission']))
