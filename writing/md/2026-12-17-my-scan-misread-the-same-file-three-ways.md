# My scan misread the same file three ways

*Published December 17, 2026 · Labels: Method, Mobile*

A network security config inside an APK is a small XML file that says, per domain, whether cleartext is allowed and which certificates are trusted. Reading it is easy. Reading it correctly is where I got three things wrong in a row, on one file, before the numbers were worth publishing.

## The artifact

`labs/apk-network-config/nsc_scan.py` opens a public APK, finds the config the manifest declares, and reports the base policy, each domain policy, pin-sets and bundled trust anchors.

    python3 nsc_scan.py app.apk

## The measurement

Three public APKs from F-Droid:

| package | declares a config | base cleartext | domain configs | cleartext domains | pin-sets | bundled trust anchors |
|---|---|---|---|---|---|---|
| `com.termux.api` 1004 | no | - | 0 | - | 0 | 0 |
| `com.keylesspalace.tusky` 33.1 | yes, `res/8G.xml` | false | 1 | `onion` | 0 | **4** |
| `org.fdroid.fdroid.privileged` 2070 | no | - | 0 | - | 0 | 0 |

The Tusky config in full: a base config with cleartext false and five trust anchors (the system store plus four bundled certificate resources), and one domain config with cleartext true for `onion`, which is the one domain that cannot present a certificate a public CA would issue. That is a considered configuration, not a hole.

## The three misreads

1. **Counting `<pin-set` gave zero, which reads as "no pinning".** The app pins with bundled trust anchors, which is a different element expressing the same intent. A count of one element is not a count of a property.
2. **Searching the whole document for `cleartextTrafficPermitted="true"` reported cleartext as allowed.** One domain config allows it and the base config forbids it, so the string is present and the answer is false for every domain except one. The scope of the search was the document rather than the element.
3. **Splitting the domain list on `<domain ` returned `includeSubdomains="true"`** instead of the domain name, because the first thing after the tag is an attribute.

All three are the same mistake in different clothes: the scan answered about the file rather than about the thing in the file the question was about. The corrected script prints the four numbers per app, and the difference between the wrong answer and the right one is a config that looks insecure and is not.

## The rule

Read the element, not the document:

1. **Count the element that expresses the property, and say which one.** Pinning is `<pin-set>` or bundled `<certificates src="@...">`; a scanner that knows one and not the other reports a false negative with confidence.
2. **Scope every search to the element it belongs to.** Base policy and domain policy are different answers to the same question, and a substring search cannot tell them apart.
3. **Parse attributes, do not split strings.** The first token after a tag is usually an attribute.
4. **Print the file and read it.** One config, thirty lines, and it takes less time than trusting a counter.

The decision point is step 4, and it is the cheapest: for a single APK the config is short enough to read, and reading it is what revealed all three errors.

## What this does not prove

Three APKs is a spot check, not a survey: it says nothing about how common bundled trust anchors are, and the two apps with no config are not thereby insecure, because platform defaults apply and they are reasonable for modern targets. It also does not test whether the app actually validates certificates at runtime, which the config only influences; a config is a statement of intent that code can override.
