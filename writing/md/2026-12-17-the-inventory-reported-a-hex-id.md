# The inventory reported a hex id, which is what the manifest actually says

*Published December 17, 2026 · Labels: Method, Android*

An Android deep-link inventory is a list of components, the schemes they accept and which of them a browser can reach. The scheme is the part that matters and the part a manifest usually does not contain: it carries a resource id, and a scanner that stops there reports `@7F130357` with total confidence.

## The artifact

`labs/deeplink-inventory/deeplink_scan.py` reads the manifest, lists every component with an intent filter, and resolves scheme names through `aapt2 dump resources`.

    export ANDROID_HOME=~/android-sdk
    python3 deeplink_scan.py app.apk

## The measurement

Three public APKs from F-Droid:

| package | filtered components | from the app | from libraries | browser-reachable | schemes |
|---|---|---|---|---|---|
| `com.keylesspalace.tusky` 33.1 | 21 | 12 | 9 | 1 | `oauth2redirect` |
| `org.fdroid.fdroid` 2.0.3 | 23 | 4 | 19 | 4 | `https` (2), `market`, `fdroidrepos`, `FDROIDREPOS`, `content`, `file` |
| `com.termux.api` 1004 | 7 | 3 | 4 | 0 | none |

Tusky's one browser-reachable component accepts `oauth2redirect`, which is an OAuth callback and entirely reasonable. F-Droid has four browser-reachable components and a scheme list that includes both `fdroidrepos` and `FDROIDREPOS`, because that is how the manifest declares them.

The first run of the scanner printed `@7F130357` in the schemes column. The manifest says `@string/oauth_scheme`; the value lives in the resource table; and the answer only appears after resolving it. A tool that reports the id is reporting what the file contains, which is not the same as what the app does.

## The rule

Two things before the inventory means anything:

1. **Resolve every indirection.** Schemes, hosts, paths and mime types are frequently string resources. `aapt2 dump resources` gives the values; a manifest reader alone gives ids.
2. **Split the app from its libraries.** Nineteen of F-Droid's twenty-three filtered components come from libraries. That changes the remediation question completely: you cannot edit a library's component, you can only override or remove it.
3. **Report browser-reachability separately from export.** A component is browser-reachable when the filter carries `BROWSABLE` and `VIEW`, which is a narrower and more useful question than whether `exported` is true.
4. **Print what the manifest declares, and say so.** `FDROIDREPOS` and `fdroidrepos` are two strings here. Whether the platform folds them is a separate question, and the inventory should not answer it silently.

The decision point is step 1. It is the same failure as reading a configuration file and calling it the configuration: the file is one hop away from the value.

## What this does not prove

It does not say any of these components is vulnerable. A browser-reachable OAuth callback is a normal design, and a library receiver with a permission is normal too. It says nothing about what the receiving code does with the intent, which is where the actual question lives, and it says nothing about whether an installed app can send the intent without user interaction, which depends on the scheme and the platform version.
