# The default is the declaration

*Published December 17, 2026 · Labels: Method, Android*

The standard way to count what an Android app exposes is to grep its manifest for `android:exported="true"`. That grep is right on new builds and wrong on old ones, and the build number it depends on appears nowhere in the component list. Over eleven public APKs the two readings differ by three components in one app, and the app is the one that hands files to other apps.

## The artifact

`labs/exported-default/exported_scan.py` walks the manifest and counts, per component, three things that are usually collapsed into one: whether the component has an intent filter, what its `android:exported` attribute literally says, and whether it names an `android:permission`. It prints the target SDK beside them.

    python3 exported_scan.py app.apk

A component with an intent filter and no `android:exported` attribute is exported on targetSdk 30 and below, and is a build error from 31 on. So the same manifest describes two different apps, and only one of them can be produced by a current toolchain.

## The measurement

Eleven public F-Droid APKs:

| package | targetSdk | components | with filter | exported=true | of those, no permission | silent |
|---|---|---|---|---|---|---|
| com.termux.api | 28 | 26 | 4 | 6 | 3 | 0 |
| com.termux | 28 | 12 | 5 | 4 | 1 | **3** |
| com.termux.widget | 28 | 12 | 6 | 6 | 4 | 0 |
| org.fdroid.fdroid.privileged | 25 | 1 | 1 | 1 | 1 | 0 |
| info.guardianproject.ripple | 34 | 5 | 1 | 1 | 1 | 0 |
| org.sufficientlysecure.keychain | 34 | 73 | 25 | 19 | 16 | 0 |
| org.schabi.newpipe | 35 | 34 | 9 | 9 | 6 | 0 |
| com.keylesspalace.tusky | 36 | 49 | 12 | 11 | 6 | 0 |
| de.danoeh.antennapod | 36 | 38 | 27 | 19 | 15 | 0 |
| me.zhanghai.android.files | 36 | 39 | 9 | 10 | 7 | 0 |
| org.fdroid.fdroid | 37 | 36 | 15 | 10 | 6 | 0 |
| **total** | | **325** | **114** | **96** | **66** | **3** |

325 components, 114 with an intent filter, 96 that say `exported="true"` out loud, 66 of those with no `android:permission` guard, and 3 that say nothing at all.

The three silent rows are all in `com.termux`, which is built for targetSdk 28: the launcher activity, its home alias, and the activity that receives files from other apps. On that build a filter alone exports them, so the grep for `exported="true"` returns 4 for an app that has 7 exported components. The two components in that same app that do write the attribute are the two that are guarded by a permission, which is the pattern you get when a developer writes the attribute only when they are adding a restriction.

The column that does not move is `silent` on the eight apps built for targetSdk 34 and above: zero everywhere. That is not discipline, it is the build system. Since targetSdk 31 an intent filter without an explicit `exported` fails the build, so the ambiguity cannot exist there. The silent class is a property of old builds only, and it is invisible to a grep on exactly the builds where it matters.

## The rule

Count three columns, and read the SDK before you interpret any of them:

1. **Count explicit true, explicit false, and silent-with-filter separately.** Collapsing them into "exported" loses the only column that depends on the build.
2. **Read targetSdk before you read a silent row.** Below 31, silent-with-filter means exported. At 31 and above the row cannot exist, so a silent row there is evidence you are reading a decoded manifest that was rebuilt, not a shipped one.
3. **Report the unguarded share as surface, not as a finding.** 66 of 96 exported components name no permission, which means any app on the device may send them an intent. Most are share targets, launchers and deep links, which is what they are for. The number tells you how many components you would have to review one at a time; it does not tell you any of them is wrong.
4. **Keep one app on an old targetSdk in the sample.** Every set of modern apps returns zero for the silent column and will convince you the column does not matter.

The decision point is step 2, and the test that tells you your scan is answering about the wrong element: if your exposed list is built by grepping `exported="true"` and it comes back empty or short on an app whose targetSdk is 30 or below and whose components have intent filters, you have read the attribute instead of the default. The manifest was telling you the truth; the attribute was simply not where the answer was.

## What this does not prove

It does not say the three silent components in `com.termux` are exploitable. An exported activity that receives a file still has to mishandle it, and a static pass cannot see that. It does not say the 66 unguarded components are a defect: an exported share target with no permission is the documented way to be a share target. And targetSdk is not the runtime: an app built for 28 runs with the behaviour of the platform it is installed on for everything except these opt-in defaults, which is why the column has to be read rather than assumed in either direction.
