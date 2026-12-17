# Eleven packages, eight keys

*Published December 17, 2026 · Labels: Method, OSINT*

Linking apps to a publisher is a count, not an anecdote, and the count is cheap: one command per file over a set of APKs, grouped by the SHA-256 of the signing certificate. Over eleven public apps the answer is eight keys, with two groups that share one, which means three of the eleven packages cannot be identified by name alone.

## The artifact

`labs/apk-signer-link/signer_link.py` runs `apksigner verify --print-certs` on each APK, reads the package name from `aapt2 dump badging`, and groups the set by Signer #1.

    python3 signer_link.py "$(which aapt2)" *.apk

## The measurement

Eleven public APKs from F-Droid, 12 seconds for the set:

| package | versionCode | signer SHA-256 (first 16) | schemes |
|---|---|---|---|
| com.keylesspalace.tusky | 145 | e946901f12bd49c6 | v2,v3 |
| com.termux | 1002 | 228fb2cfe90831c1 | v2,v3 |
| com.termux.api | 1004 | 228fb2cfe90831c1 | v2,v3 |
| com.termux.widget | 1001 | 228fb2cfe90831c1 | v2,v3 |
| de.danoeh.antennapod | 3130095 | 179430565a4a04bf | v1,v2,v3 |
| info.guardianproject.ripple | 170 | 927f7e38b6acbecd | v1,v2,v3 |
| me.zhanghai.android.files | 40 | 9c22a742fa200c85 | v1,v2,v3 |
| org.fdroid.fdroid | 2000053 | 43238d512c1e5eb2 | v2,v3 |
| org.fdroid.fdroid.privileged | 2070 | 43238d512c1e5eb2 | v1 |
| org.schabi.newpipe | 1017 | 964dfa418e663901 | v1,v2,v3 |
| org.sufficientlysecure.keychain | 60400 | 2805a6f465acb923 | v1,v2,v3 |

Eleven packages, eight distinct signers. Two groups share a key: three Termux packages and the F-Droid pair. So three of the eleven packages belong to a set whose membership is not visible in their names, and the certificate is the only field that says so.

The scheme column is the second reading. Every package here verifies on v2 and v3 except `org.fdroid.fdroid.privileged`, which is v1 only, and it is the package trusted by an app that verifies on v2 and v3. Same key, different protection, and the difference is one column away from the digest everyone quotes.

## The rule

Turn the link into a number before you use it:

1. **Group by digest, count the groups, and report both numbers.** "Eight keys over eleven packages" says more than any single pair, because it tells a reader how much of the set is ambiguous by name.
2. **Report the scheme beside the digest.** A v1-only package in a group of v2 packages is a different risk posture inside the same custody.
3. **Name the groups, not just the count.** A group of three sibling packages is a product family; a 12.8MB app and its 37KB privileged extension is a trust relationship that the signature is enforcing.
4. **Keep the sample honest.** These are eleven popular F-Droid apps with public build pipelines, which is a sample of convenience and not a survey of any store.

The decision point is step 2. The digest answers "same key"; the scheme answers "same protection", and only one of those is usually quoted.

## What this does not prove

It does not say the shared-key packages are the same publisher in any legal sense: keys are shared with contractors, sold with projects, and occasionally leak. It does not say the v1-only package is exploitable, only that its archive is not covered by a whole-file signature. And eleven packages is a spot check; a real survey would need hundreds and a way to sample them that is not "apps I happened to download".
