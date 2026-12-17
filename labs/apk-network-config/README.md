# apk-network-config

Read the network security config out of a public APK and count what it contains,
rather than what a substring search suggests.

    python3 nsc_scan.py app.apk    # needs androguard

## The recorded run

Three public APKs from F-Droid, as of 2026-12-17:

| package | declares a config | base cleartext | domain configs | cleartext domains | pin-sets | bundled trust anchors |
|---|---|---|---|---|---|---|
| com.termux.api 1004 | no | - | 0 | - | 0 | 0 |
| com.keylesspalace.tusky 33.1 | yes (res/8G.xml) | false | 1 | `onion` | 0 | 4 |
| org.fdroid.fdroid.privileged 2070 | no | - | 0 | - | 0 | 0 |

The Tusky config in full: base-config with cleartext false and five trust
anchors (system plus four bundled certificate resources), and one domain-config
with cleartext true for `onion`, which is the one domain that cannot present a
certificate a public CA would issue.

## Three ways this scan misread the same file before it was fixed

1. Counting `<pin-set` gave 0, which reads as "no pinning". The app pins with
   bundled trust anchors, which is a different element and the same intent.
2. Searching the whole document for `cleartextTrafficPermitted="true"` reported
   cleartext as allowed, because one domain-config allows it while the base
   config forbids it. The scope of the search was the document, not the element.
3. Splitting the domain list on `<domain ` returned the attribute string
   `includeSubdomains="true"` instead of the domain name.
