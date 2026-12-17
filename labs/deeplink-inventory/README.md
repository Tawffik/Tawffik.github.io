# deeplink-inventory

Which components accept intents, from which schemes, and which of those a
browser can reach. Schemes are resolved through `aapt2 dump resources`, because
a scheme in a manifest is usually a string resource and the manifest carries
only the id.

    export ANDROID_HOME=~/android-sdk
    python3 deeplink_scan.py app.apk

## The recorded run

Three public APKs from F-Droid, 2026-12-17:

| package | components with a filter | from the app | from libraries | browser-reachable | schemes |
|---|---|---|---|---|---|
| com.keylesspalace.tusky 33.1 | 21 | 12 | 9 | 1 | oauth2redirect |
| org.fdroid.fdroid 2.0.3 | 23 | 4 | 19 | 4 | https(2), market, fdroidrepos, FDROIDREPOS, content, file |
| com.termux.api 1004 | 7 | 3 | 4 | 0 | none |

Two things the inventory had to do before it said anything true:

1. **Resolve the scheme.** The first run printed `@7F130357` for Tusky, because
   the scheme is `@string/oauth_scheme`; the value is `oauth2redirect` and it
   appears only after `aapt2 dump resources`.
2. **Separate the app from its libraries.** Nineteen of fdroid's twenty-three
   filtered components come from libraries, so a reader who counts only their
   own package's components is counting a fifth of the surface.

`FDROIDREPOS` and `fdroidrepos` are listed as the manifest declares them, as two
strings. The inventory reports; it does not decide whether the platform treats
them as one.
