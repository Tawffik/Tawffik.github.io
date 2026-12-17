# An exported count is not a finding until one flipped flag moves it by one

*Published December 17, 2026 · Labels: Method, Mobile*

Every static pass over an Android app produces the same shape of sentence: this many components, this many exported, this many without a permission. The numbers are easy and they feel like findings. They are not findings, because a count cannot be wrong in a way you would notice. The test that turns a count into a check takes one flag, one rebuild and one more run.

## The artifact

`labs/apk-static-pass/static_pass.py` reads an APK's manifest and reports every component, whether it is exported, whether a permission attribute guards it and whether it carries an intent filter. `apktool` decodes the same APK to a text manifest and rebuilds it.

    python3 static_pass.py app.apk > pass.json
    java -jar apktool.jar d -s -f -o dec app.apk
    sed -i 's/android:exported="false"/android:exported="true"/' dec/AndroidManifest.xml   # one line
    java -jar apktool.jar b dec -o twin.apk
    python3 static_pass.py twin.apk > twin-pass.json

The twin is unsigned and is never installed. It exists to be parsed.

## The measurement

A public open-source app, Tusky 33.1 (`com.keylesspalace.tusky`, versionCode 145) from F-Droid, minSdk 24, targetSdk 36. Decode took 4.0s, rebuild 2.6s, each pass 0.3s.

| | original | twin |
|---|---|---|
| components declared | 49 | 49 |
| exported | 11 | 12 |
| exported, with an intent filter | 9 | 10 |
| exported, with a permission attribute | 5 | 5 |
| exported, unguarded | 6 | 7 |

The two manifests differ on one line: the exported flag on `com.keylesspalace.tusky.components.search.SearchActivity`. The set difference between the two lists of exported component names is exactly that one name. The total component count did not move, the guarded count did not move, and the two numbers that should have moved by one moved by one.

That is the whole test. If the delta is one component, the check can see a flag. If the delta is zero, the check is reading something other than what you think. If the delta is two or more, something else in the rebuild changed and every number from the first run is suspect.

## The rule

Before you quote a component count as if it meant something, spend one rebuild proving the counter discriminates:

1. **Run the pass on the original and keep the full component list, not just the counts.** Counts hide the case where two changes cancel out.
2. **Flip exactly one flag.** One component's `exported`, from false to true. Not a permission, not an intent filter, not two flags: one, so the expected delta is one.
3. **Rebuild and re-run the same pass.** Compare the sets, not the totals.
4. **Read the delta.** One added component and nothing else: the check works, and your original numbers are worth something. Zero or more than one: fix the check before you write another sentence about the app.

The decision point people skip is step 4. A zero delta gets explained away as "the rebuild probably normalised it" and the original count is published anyway.

## What the number does mean once it has passed

Six exported components carry no permission attribute, five of those carry an intent filter. That is a fact about the manifest, and it is the only fact here. An exported component is not a vulnerability: it is a door that the system will let another app knock on. Whether the knock is answered safely is a question for the code behind it, and whether a permission attribute on the other five is an adequate permission is a separate question again, because a named permission can be a signature permission, a normal permission that anything can hold, or a typo.

## What this does not prove

It does not say the app is insecure, and it does not say the twin is a realistic mistake. It says the counter can be trusted to see the flag it claims to count, which is the smallest thing a static pass has to get right before any of its other numbers are worth reading.
