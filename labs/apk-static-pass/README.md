# apk-static-pass

`static_pass.py` counts what an APK's manifest exposes, and `apktool` rebuilds
the same APK with one flag flipped so you can prove the count discriminates.

    pip install androguard
    curl -sLO https://f-droid.org/repo/com.keylesspalace.tusky_145.apk
    python3 static_pass.py com.keylesspalace.tusky_145.apk > pass.json

    java -jar apktool.jar d -s -f -o dec com.keylesspalace.tusky_145.apk
    sed -i 's/android:exported="false"/android:exported="true"/' dec/AndroidManifest.xml   # one line only
    java -jar apktool.jar b dec -o twin.apk
    python3 static_pass.py twin.apk > twin-pass.json

The twin is unsigned and is never installed. It exists to be parsed.

## The run recorded here

Tusky 33.1 (com.keylesspalace.tusky), versionCode 145, from F-Droid.
minSdk 24, targetSdk 36. Decode 4.0s, rebuild 2.6s, each pass 0.3s.

| | original | twin |
|---|---|---|
| components declared | 49 | 49 |
| exported | 11 | 12 |
| exported, with an intent filter | 9 | 10 |
| exported, with a permission attribute | 5 | 5 |
| exported, unguarded | 6 | 7 |

The only difference between the two manifests is line 92, the exported flag on
`com.keylesspalace.tusky.components.search.SearchActivity`. The set difference
of exported component names is exactly that one name.

A permission attribute on an exported component is not a check that the
permission is adequate; it is a check that something was named.
