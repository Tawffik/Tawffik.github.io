# The permission you never name

*Published December 17, 2026 · Labels: Method, Android*

There is a check that looks like an inventory and is really a string search: take the permissions an app declares, then search its code for each permission name, and report the ones that never appear as declared-but-unused. Over eleven public APKs that search returns 100 rows out of 147 declarations. Its most frequent hit is `INTERNET`: never written down in eight of the eleven apps, and in all eight the network classes are in the same dex that lacks the string.

The search is not wrong. It is answering a different question than the one it appears to answer.

## The artifact

`labs/permission-refs/perm_scan.py` reads the manifest for declared `uses-permission` entries, loads every `.dex` string pool in the APK, and marks each declared permission as named or never named. Then it does the second half, which is the part that makes the output usable: for each never-named permission it looks for the framework classes that permission gates, and reports `api present`, `api absent`, or `no hint` where I have no class mapping.

    python3 perm_scan.py app.apk

The hint table is 14 entries, hand-written, and it is the honest limit of the tool: a row with no hint is a row the tool cannot settle, not a row that is clean.

## The measurement

Eleven public F-Droid APKs, one run each:

| package | declared | named in dex | never named | api present | api absent |
|---|---|---|---|---|---|
| com.termux.api | 35 | 16 | 19 | 4 | 2 |
| org.fdroid.fdroid | 30 | 6 | 24 | 8 | 0 |
| org.sufficientlysecure.keychain | 17 | 6 | 11 | 5 | 0 |
| com.termux | 15 | 1 | 14 | 4 | 2 |
| me.zhanghai.android.files | 14 | 5 | 9 | 4 | 0 |
| de.danoeh.antennapod | 11 | 3 | 8 | 4 | 0 |
| org.schabi.newpipe | 11 | 3 | 8 | 4 | 0 |
| com.keylesspalace.tusky | 10 | 5 | 5 | 3 | 1 |
| com.termux.widget | 2 | 0 | 2 | 0 | 1 |
| org.fdroid.fdroid.privileged | 2 | 2 | 0 | 0 | 0 |
| info.guardianproject.ripple | 0 | 0 | 0 | 0 | 0 |
| **total** | **147** | **47** | **100** | **36** | **6** |

147 declarations, 47 named somewhere in the dex, 100 never named. Now the part that decides whether the 100 mean anything. Of those 100 rows, 42 have a class hint the tool can check. In 36 of the 42 the gating API is present in the dex, which means the permission is used by code that never spells its name. In 6 the API is absent, which is a candidate for genuinely unused and is not proof of it.

So on the subset the tool can check, the "declared but unused" reading is wrong 36 times out of 42, and unproven on the remaining 6.

The `INTERNET` row is the one to look at, because it is the control that moves in the direction you would not expect. Eight apps never name it. All eight contain `Ljava/net/Socket;`, `Ljava/net/URL;` or `Lokhttp3/` in the same pool that lacks the string. The permission is not missing from their behaviour, only from their constant pool.

The row that does not move is `DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`: never named in 8 of 11 apps, and correctly so, because it is a signature permission the AndroidX library declares for itself so that it can register non-exported receivers. Nobody was ever going to write it in app code. A string search cannot tell that row apart from `INTERNET`, and the two are opposites.

## The rule

If you run a permission search, report it this way or not at all:

1. **Publish the checkable subset beside the total.** "100 never named" is a string result. "42 checkable, 36 with the gating API present" is a finding. The gap between the two numbers is the part of your output you cannot defend.
2. **State what the pool contains.** The dex includes every bundled library, so "named in the dex" means "named by the app or by something it shipped", not "named by the developer". An app that never writes `INTERNET` because OkHttp writes it for it looks unused to this check.
3. **Never report a permission as unused from a string search.** The only defensible output is three buckets: used (API present, string absent), unused candidate (API absent, string absent), and unknown (no hint). Most rows land in unknown, and that is the answer, not a defect.
4. **Keep a known-used row in the table.** `INTERNET` on a networked app belongs in every run. If your scan reports it as unused, your scan is answering about literals and you have just found out for free.

The decision point is step 1. A search whose never-named count is published without its checkable count invites exactly one wrong action: deleting a permission that a library needs at runtime, which fails at the first network call on a device and never in your test suite.

## What this does not prove

It does not say any of these apps declare a permission they do not use. The 6 API-absent rows are candidates, not findings: `VIBRATE` is legitimately used through `NotificationChannel.enableVibration` and `VibratorManager` without ever naming `android.os.Vibrator`, so my own hint table under-reports. It does not say the apps are over-privileged; 35 declarations in one package is a large surface, and a surface count is not a severity. And eleven apps with public build pipelines is a sample of convenience, not a survey.
