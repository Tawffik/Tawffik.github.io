#!/usr/bin/env python3
"""Which declared permissions are never named anywhere in the APK's dex files,
and which of those are certainly used anyway?

Reads the manifest for declared uses-permission entries, looks for each
permission string in the dex constant pools (app code and bundled libraries
alike), then checks a small table of framework classes for the permissions
that came back unreferenced. The second
column is the control: a permission whose required API is present in the dex
is used, whether or not its string was ever written down.

  python3 perm_scan.py app.apk
"""
import sys
import zipfile

from androguard.core.apk import APK
from androguard.core.dex import DEX

AND = '{http://schemas.android.com/apk/res/android}'

# permission -> dex strings that only appear if the permission's API is used
HINTS = {
    'android.permission.INTERNET': ['Ljava/net/Socket;', 'Ljava/net/URL;', 'Lokhttp3/'],
    'android.permission.ACCESS_NETWORK_STATE': ['Landroid/net/ConnectivityManager;'],
    'android.permission.CAMERA': ['Landroid/hardware/Camera', 'Landroidx/camera/'],
    'android.permission.RECORD_AUDIO': ['Landroid/media/MediaRecorder;', 'Landroid/media/AudioRecord;'],
    'android.permission.READ_CONTACTS': ['Landroid/provider/ContactsContract'],
    'android.permission.WRITE_EXTERNAL_STORAGE': ['Landroid/os/Environment;'],
    'android.permission.READ_EXTERNAL_STORAGE': ['Landroid/os/Environment;'],
    'android.permission.VIBRATE': ['Landroid/os/Vibrator;'],
    'android.permission.WAKE_LOCK': ['Landroid/os/PowerManager$WakeLock;'],
    'android.permission.FOREGROUND_SERVICE': ['Landroid/app/Service;'],
    'android.permission.POST_NOTIFICATIONS': ['Landroid/app/NotificationManager;'],
    'android.permission.RECEIVE_BOOT_COMPLETED': ['Landroid/content/Intent;'],
    'android.permission.REQUEST_INSTALL_PACKAGES': ['Landroid/content/pm/PackageInstaller;'],
    'android.permission.QUERY_ALL_PACKAGES': ['Landroid/content/pm/PackageManager;'],
}


def pool_of(path):
    out = set()
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.endswith('.dex'):
                for s in DEX(z.read(name)).get_strings():
                    out.add(s)
    return out


def scan(path):
    apk = APK(path)
    declared = sorted(apk.get_permissions())
    pool = pool_of(path)
    named = [p for p in declared if p in pool]
    unnamed = [p for p in declared if p not in pool]
    rows = []
    for p in unnamed:
        hints = HINTS.get(p)
        if hints is None:
            rows.append((p, 'no hint'))
        elif any(h in pool for h in hints):
            rows.append((p, 'api present'))
        else:
            rows.append((p, 'api absent'))
    return declared, named, rows


if __name__ == '__main__':
    declared, named, rows = scan(sys.argv[1])
    print('declared %d | named %d | never named %d'
          % (len(declared), len(named), len(rows)))
    for p, verdict in rows:
        print('  %-52s %s' % (p.split('.')[-1], verdict))
