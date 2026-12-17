# apk-signer-link

`signer_link.py` groups APKs by signing certificate. The package name, label,
icon and description are all chosen by whoever built the file; the certificate
is the only field that says which key signed it.

    export JAVA_HOME=~/jdk17
    export PATH=~/android-sdk/build-tools/34.0.0:$JAVA_HOME/bin:$PATH
    python3 signer_link.py "$(which aapt2)" *.apk

## The recorded run

Eight public APKs from F-Droid, 7.3s total.

| package | versionCode | signer SHA-256 (first 16) | schemes |
|---|---|---|---|
| com.keylesspalace.tusky | 145 | e946901f12bd49c6 | v2,v3 |
| com.termux | 1002 | 228fb2cfe90831c1 | v2,v3 |
| com.termux.api | 1004 | 228fb2cfe90831c1 | v2,v3 |
| de.danoeh.antennapod | 3130095 | 179430565a4a04bf | v1,v2,v3 |
| me.zhanghai.android.files | 40 | 9c22a742fa200c85 | v1,v2,v3 |
| org.fdroid.fdroid | 2000053 | 43238d512c1e5eb2 | v2,v3 |
| org.fdroid.fdroid.privileged | 2070 | 43238d512c1e5eb2 | v1 |
| org.schabi.newpipe | 1017 | 964dfa418e663901 | v1,v2,v3 |

8 packages, 6 distinct signers, 2 pairs of different package names sharing one
signer. The same certificate signs a 12.8MB app and a 37KB plugin
(org.fdroid.fdroid and its privileged extension), and another one signs a
114MB terminal and its 4MB API companion (com.termux and com.termux.api).

The scheme column is the second finding: org.fdroid.fdroid.privileged verifies
on v1 only, while the app that trusts it verifies on v2 and v3. v1 signs each
entry's digest; v2 adds a signature over the whole file.
