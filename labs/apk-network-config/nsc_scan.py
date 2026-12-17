#!/usr/bin/env python3
"""Read the network security config out of a public APK, and count what it
actually contains rather than what a substring search suggests.

  python3 nsc_scan.py app.apk

Needs androguard. Reports: whether a config is declared, the base-config
cleartext policy, each domain-config with its policy, pin-sets, and bundled
trust anchors.
"""
import sys
import zipfile

from androguard.core.axml import AXMLPrinter
from androguard.core.apk import APK


def scan(path):
    apk = APK(path)
    manifest = apk.get_android_manifest_axml().get_xml().decode('utf-8', 'replace')
    declared = 'networkSecurityConfig' in manifest
    xml = None
    where = None
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not (name.startswith('res/') and name.endswith('.xml')):
                continue
            try:
                candidate = AXMLPrinter(z.read(name)).get_xml().decode('utf-8', 'replace')
            except Exception:
                continue
            if 'network-security-config' in candidate:
                xml, where = candidate, name
                break
    if xml is None:
        return {'package': apk.get_package(), 'declared': declared, 'config': None,
                'base_cleartext': None, 'domain_configs': 0, 'cleartext_domains': [],
                'pin_sets': 0, 'bundled_trust_anchors': 0,
                'trusts_user_cas': False, 'ct_disabled': False}
    base = 'unknown'
    if '<base-config' in xml:
        head = xml.split('<base-config', 1)[1].split('>', 1)[0]
        base = 'true' if 'cleartextTrafficPermitted="true"' in head else 'false'
    cleartext_domains = []
    for chunk in xml.split('<domain-config')[1:]:
        head, body = chunk.split('>', 1)
        if 'cleartextTrafficPermitted="true"' in head:
            for d in body.split('</domain-config>')[0].split('<domain ')[1:]:
                cleartext_domains.append(d.split('>', 1)[1].split('</domain>')[0].strip())
    return {'package': apk.get_package(), 'declared': declared, 'config': where,
            'base_cleartext': base,
            'domain_configs': xml.count('<domain-config'),
            'cleartext_domains': cleartext_domains,
            'pin_sets': xml.count('<pin-set'),
            'bundled_trust_anchors': xml.count('<certificates src="@'),
            'trusts_user_cas': 'src="user"' in xml,
            'ct_disabled': 'certificateTransparency enabled="false"' in xml}


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(scan(p))
