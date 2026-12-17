# android-fixture

An APK built from the Android command line, with planted flaws, and a fixed
twin built from a second manifest. No Gradle, no IDE, no root.

    export JAVA_HOME=~/jdk17 ANDROID_HOME=~/android-sdk
    ./build.sh                     # javac, d8, aapt2 link, zipalign, apksigner
    aapt2 dump xmltree --file AndroidManifest.xml out/fixture-vulnerable.apk > v.xml
    aapt2 dump xmltree --file AndroidManifest.xml out/fixture-fixed.apk > f.xml
    python3 fixture_check.py --vulnerable v.xml --fixed f.xml --expect expected.json

## The declared flaws

| component | flag | vulnerable | fixed |
|---|---|---|---|
| application | allowBackup | true | false |
| application | usesCleartextTraffic | true | false |
| NotesProvider | exported | true | false |
| NotesProvider | permission | none | io.zt.fixture.permission.NOTES (signature) |
| NotesReceiver | exported | true | false |
| NotesReceiver | intent-filter action | io.zt.fixture.PING | removed |

## The recorded run

`./build.sh` builds and signs both APKs in 4.5s, 12,713 bytes each, same
signer (`CN=Zero Track Fixture`, SHA-256 932d2fcf...). Both declare three
components: one activity, one receiver, one provider.

`static_pass.py`: exported 3 to 1, unguarded 3 to 1. The one that remains is
the launcher activity, which is the point: the twin closed two doors, not all
of them.

`fixture_check.py --record` found 12 attribute differences between the two
manifests. All 12 are in the declared list above (the permission element
contributes its name and protection level, and removing the intent filter
contributes its action). `fixture_check.py --expect expected.json` passes on
exactly those 12 and fails on any difference that is not declared, on a
declared difference that is missing, and on a count that does not match.

Line numbers, resource ids and the version fields are ignored by the checker;
everything else has to match.

`out/` is build output and is not committed; `build.sh` regenerates it,
including a throwaway keystore (`fixturepass`, `CN=Zero Track Fixture`) that
signs nothing but these two APKs.
