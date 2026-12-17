import json, sys
from androguard.core.apk import APK

path = sys.argv[1]
a = APK(path)
out = {}
out['path'] = path
out['package'] = a.get_package()
out['versionName'] = a.get_androidversion_name()
out['minSdk'] = a.get_min_sdk_version()
out['targetSdk'] = a.get_target_sdk_version()
out['permissions_requested'] = sorted(a.get_permissions())
comps = {}
for kind, fn in (('activity', a.get_activities), ('service', a.get_services),
                 ('receiver', a.get_receivers), ('provider', a.get_providers)):
    names = sorted(fn())
    comps[kind] = names
out['counts'] = {k: len(v) for k, v in comps.items()}
out['counts']['total'] = sum(len(v) for v in comps.values())

# exported analysis from the parsed manifest
from lxml import etree
root = etree.fromstring(a.get_android_manifest_axml().get_xml())
AND = '{http://schemas.android.com/apk/res/android}'
exported, guarded, filtered = [], [], []
for tag in ('activity', 'activity-alias', 'service', 'receiver', 'provider'):
    for el in root.iter(tag):
        name = el.get(AND + 'name')
        exp = el.get(AND + 'exported')
        perm = el.get(AND + 'permission')
        has_filter = el.find('intent-filter') is not None
        if exp == 'true' or (exp is None and has_filter):
            exported.append({'kind': tag, 'name': name, 'explicit': exp == 'true',
                             'permission': perm, 'intent_filter': has_filter})
            if has_filter:
                filtered.append(name)
            if perm:
                guarded.append(name)
out['exported'] = exported
out['exported_count'] = len(exported)
out['exported_explicit_count'] = sum(1 for e in exported if e['explicit'])
out['exported_with_intent_filter'] = len(filtered)
out['exported_with_permission'] = len(guarded)
out['exported_unguarded'] = len(exported) - len(guarded)
out['exported_unguarded_filtered'] = sum(1 for e in exported if not e['permission'] and e['intent_filter'])
print(json.dumps(out, indent=1))
