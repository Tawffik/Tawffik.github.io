# A package name is not an identity; the certificate is

*Published December 17, 2026 · Labels: OSINT, Mobile*

Linking two apps to one publisher is a claim about a key, and almost everything else in an APK is chosen by whoever built the file. The label, the icon, the package prefix, the description: all of it can be copied, and a name that looks official is exactly what a repackaged build would choose. One field is not free to invent, because the signature has to verify. Comparing that field across a set of APKs takes one command per file and answers a question that name-matching only guesses at.

## The artifact

`labs/apk-signer-link/signer_link.py` runs `apksigner verify --print-certs` on each APK, reads the package name from `aapt2 dump badging`, and groups the set by the SHA-256 of Signer #1.

    python3 signer_link.py "$(which aapt2)" *.apk

## The measurement

Eight public APKs from F-Droid, 7.3 seconds for the whole set.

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

Eight packages, six distinct signers, two pairs of different package names sharing one signer: a 12.8MB app and a 37KB plugin, and a 114MB terminal and its 4MB API companion.

The plugin pair is the reason this matters rather than being trivia. A privileged extension is not trusted because of its name; the app that grants the privileges checks the signature, so the shared certificate is the authorization. Whoever holds that key can ship an update to either package.

The scheme column is the second finding, and it is the one people skip. `org.fdroid.fdroid.privileged` verifies on v1 only, while the app that trusts it verifies on v2 and v3. v1 signs each entry's digest; v2 adds a signature over the whole file. Same key, materially different protection.

## The rule

Before you claim two apps come from one publisher, compare certificates and read the scheme lines:

1. **Read the certificate from the file you have.** Not from a store page, not from a search result. `apksigner verify --print-certs app.apk` prints the SHA-256 of Signer #1.
2. **Group by that digest.** Two different package names with one digest is one key. Two identical names with two digests is not one publisher, whatever the labels say.
3. **Read the schemes.** v1-only means per-entry digests without a signature over the archive. Record it next to the digest, because a link between two packages signed at different protection levels is a weaker link than the digest alone suggests.
4. **Read the signer count and any rotation lineage.** More than one signer, or a lineage, means the current key is not the only key that has ever shipped this package.

The three lookalikes, which is where name-matching goes wrong:

- **Same certificate, same package, different content:** the same key signed a different build. Either an official variant or a rebuild by whoever holds the key, and the certificate cannot tell you which.
- **Same certificate, different package:** one key, two names. Shared custody, which is a fact about the key and not about who wrote the code.
- **Different certificate, same package:** a fork, a repackage, or an attack. The certificate tells you it is not the same publisher; it does not tell you which of the three it is.

## What this does not prove

A shared certificate is shared custody of a key, not shared authorship. Keys are shared between contractors, sold with a project, and occasionally leak, so the digest links files and never people. It also says nothing about whether the code is good: a correctly signed APK can be signed by a key nobody should trust, and a self-signed certificate carries no authority beyond the fact that it is consistent. The v1-only observation is a statement about what the signature covers, not a working attack.
