# Eleven APKs, four configs, and three that trust the proxy's certificate

*Published December 17, 2026 · Labels: Method, Mobile*

An app's network security config is a short XML file that says which domains may speak cleartext and which certificates it trusts. Reading eleven public APKs gives a table that is more interesting than any single app: most ship no config at all, and of the four that do, three permit cleartext at the base and three trust user-installed certificates.

## The artifact

`labs/apk-network-config/nsc_scan.py` opens an APK, finds the config the manifest declares, and reports the base policy, the domain policies, pin-sets, bundled trust anchors, whether user certificates are trusted, and whether certificate transparency is disabled.

    python3 nsc_scan.py app.apk

## The measurement

Eleven public APKs from F-Droid, 2026-12-17:

| package | config | base cleartext | cleartext domains | trusts user CAs | bundled anchors | CT disabled |
|---|---|---|---|---|---|---|
| com.keylesspalace.tusky | yes | false | `onion` | no | 4 | no |
| de.danoeh.antennapod | yes | **true** | - | **yes** | 0 | no |
| me.zhanghai.android.files | yes | **true** | - | **yes** | 0 | no |
| org.fdroid.fdroid | yes | **true** | `onion` | **yes** | 0 | yes |
| com.termux, com.termux.api, com.termux.widget | no | - | - | - | - | - |
| info.guardianproject.ripple | no | - | - | - | - | - |
| org.fdroid.fdroid.privileged | no | - | - | - | - | - |
| org.schabi.newpipe | no | - | - | - | - | - |
| org.sufficientlysecure.keychain | no | - | - | - | - | - |

Eleven APKs: four declare a config, seven do not. Of the four, three permit cleartext at the base, three trust user-installed certificates, one bundles four custom trust anchors, none uses a `<pin-set>`, and one disables certificate transparency at the base.

The cleartext-permitting base configs are a decision, and a defensible one: an app that talks to user-configured servers cannot know in advance which of them speak HTTPS. The same is true of trusting user certificates, which is what makes a debugging proxy work. The table is not a list of mistakes; it is a list of postures, and the useful part is that you can read all of them out of the APK in a second each.

## The rule

Read the config before you say anything about the app's transport security:

1. **Find the config, do not assume the default.** Seven of eleven ship none, which means the platform default applies, and for a modern target that default forbids cleartext. Reporting "no config" as a finding is wrong; reporting the default it implies is right.
2. **Read the base and the domains separately.** A base that permits cleartext with one domain that forbids it is a different posture from the reverse, and a substring search cannot tell them apart.
3. **Name the element that expresses the property you are asking about.** Pinning is `<pin-set>` or bundled `<certificates src="@...">`. Searching for one and finding zero is not evidence of the other being absent.
4. **Count trust of user certificates.** It is the field that decides whether a proxy can see the traffic, which is the question most reviews actually have in mind.

The decision point is step 1. The absence of a config is a fact about the file; the posture comes from the file plus the target SDK, and only the pair answers the question.

## What this does not prove

Eleven APKs is a sample of convenience, not a survey: they are popular F-Droid apps with open build pipelines, and a store sample would differ. A config is a statement of intent that code can override, so none of these rows says what the app actually does at runtime. And the count of pin-sets says nothing about whether the app validates certificates some other way, which is exactly the mistake the earlier piece in this series made three times.
