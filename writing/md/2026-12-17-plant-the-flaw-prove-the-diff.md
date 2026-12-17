# Plant the flaw, then prove the fix is the only difference

*Published December 17, 2026 · Labels: Method, Android*

A fixed twin is the most useful thing in a mobile lab and the easiest thing to fake. Build the vulnerable app, build the "fixed" one, run your check, watch it go green, and nothing in that sequence tells you whether the fix closed the flaws you named or the build quietly changed something else as well. The check that settles it is a manifest diff with a declared list, and it takes one file.

## The artifact

`labs/android-fixture/` builds two signed APKs from the Android command line, no Gradle and no IDE: one Java source tree, one launcher activity, a content provider and a broadcast receiver, and two manifests. `build.sh` runs `javac`, `d8`, `aapt2 link`, `zipalign` and `apksigner`, and the whole pair builds in 4.5 seconds.

The flaws are declared in advance, because a flaw you discover after the fact is a flaw you can rationalise:

| component | flag | vulnerable | fixed |
|---|---|---|---|
| application | allowBackup | true | false |
| application | usesCleartextTraffic | true | false |
| NotesProvider | exported | true | false |
| NotesProvider | permission | none | signature permission |
| NotesReceiver | exported | true | false |
| NotesReceiver | intent-filter action | `io.zt.fixture.PING` | removed |

`fixture_check.py` dumps both manifests with `aapt2 dump xmltree`, compares them attribute by attribute, and fails if the difference is not exactly that list.

## The measured run

Both APKs are 12,713 bytes and signed with the same key, so the signer is not one of the differences. Each declares three components: one activity, one receiver, one provider.

The static pass moves as declared: exported components 3 to 1, unguarded exported components 3 to 1. The one that remains is the launcher activity, which is the honest result rather than a failure: the twin closed two doors, not all of them, and a fix that closed every exported component would have broken the app.

The manifest diff found 12 attribute differences. All 12 are in the declared list: five flags, plus the permission element's name and protection level, plus the removed intent filter's action, counted once for each side. `fixture_check.py --expect expected.json` passes on exactly those 12.

Both falsifiers fail as they should. Drop one row from the expectation and the check reports an undeclared difference on `allowBackup`. Pass the fixed build as both sides and it reports 12 declared differences missing, which is what a fix that never reached the build looks like. A fixture check you have not tried to break is a fixture check you have not tested.

## The rule

Write the flaw list before you write the fix, then make the check enforce it:

1. **Declare every difference you intend.** Six rows above, each naming a component and an attribute. A row you cannot name is a change you have not thought about.
2. **Record the diff once, by hand, and read it.** `--record` exists so a person looks at the full list before it becomes the expectation. If a row surprises you, it is either a flaw you forgot to declare or a build artefact you need to exclude on purpose.
3. **Then check against the record.** The check fails three ways: a difference that is not declared, a declared difference that is missing (your fix did not make it into the build), and a count that does not match. A fix that silently failed to apply is the failure mode this catches, and it is a common one, because `aapt2 link` will happily build a manifest that never contained your edit.
4. **Exclude only what you can name.** Line numbers and the version fields are ignored because they change with any edit. Everything else has to match. An exclusion list that grows quietly is the same defect one level up.

The decision point is step 2. Recording the diff and reading it is five seconds of attention, and it is the only moment where an undeclared change is cheap to catch.

## What this does not prove

Nothing here runs. The provider is never queried, the receiver never fires, and no device or emulator is involved; this is a static fixture on a loopback-free build, and the APKs were never installed anywhere. It does not say the fixed build is secure either: it says the fixed build differs from the vulnerable one in exactly the six places I claimed, which is the precondition for any claim that the fix worked.
