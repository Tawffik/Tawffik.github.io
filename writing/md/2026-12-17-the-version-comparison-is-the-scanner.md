# The version comparison is the scanner

*Published December 17, 2026 · Labels: Method, AppSec*

A dependency check has one job that sounds trivial and is not: decide whether the version you have is inside the range the advisory describes. Get that wrong and the tool still looks excellent. It flags every vulnerable package you plant, so every demo passes, and it also flags one clean dependency in five, which is the number that decides whether anyone keeps it enabled.

## The artifact

`labs/dep-gate/dep_gate.py` holds eight advisories, two hundred dependencies, and three passes of the same check.

    python3 dep_gate.py

The corpus is built so each class is exact: 48 versions strictly below the fixed version, 48 at or above it (including one double-digit patch and one minor bump), 48 packages whose name contains a flagged package's name (`alpha-cli` against an advisory for `alpha`), and 56 unrelated.

## The measurement

| pass | detected | false positives | missed |
|---|---|---|---|
| v1, string comparison | 48 of 48 | 29 of 152 (19.1%) | 0 |
| v2, version tuple comparison | 48 of 48 | 0 of 152 | 0 |
| v3, version tuple plus ecosystem check | 48 of 48 | 0 of 152 | 0 |

v1 is not a strawman. Comparing the version strings is the obvious implementation, it catches every vulnerable dependency in the corpus, and it fails on one specific shape: `"2.9.10" < "2.9.4"` is true as a string, because the character `1` sorts before `4`. Every dependency with a double-digit patch number, or a minor version that crosses from one digit to two, is reported as vulnerable when it is fine.

That is 29 of 152 clean dependencies flagged, 19.1%, on a corpus with only eight packages in it. The rate rises with the number of packages whose versions have ever crossed a digit boundary, which on a real dependency tree is most of them.

v2 compares tuples of integers and both columns go clean. v3 adds an ecosystem field to the match and changes nothing here, and the table says so rather than implying it helped: the fix that mattered was the comparison.

## The rule

Test the comparison before you trust the scanner:

1. **Build the corpus so each class is exact.** Vulnerable strictly below the fixed version, patched at or above it. A corpus where a "vulnerable" row is actually patched makes the detection column meaningless.
2. **Include the digit-boundary cases.** `2.9.9` to `2.9.10`, `1.9` to `1.10`, a major bump. These are the rows that separate a string comparison from a version comparison, and they are the rows a generated corpus usually omits.
3. **Report detection and false positives as a pair, per pass.** 48 of 48 with 29 false positives is a different tool from 48 of 48 with 0, and only one number was on the dashboard.
4. **Say when a change made no difference.** The ecosystem check is in v3 because it belongs in a real tool, not because this corpus needed it. A table that reports the null result is the reason the other rows can be trusted.

The decision point is step 2. If your corpus has no version that crosses a digit boundary, your test cannot see the bug that this class of tool actually ships with.

## What this does not prove

Eight advisories and two hundred rows is a fixture, not a benchmark: real advisory ranges include exclusive upper bounds, epoch prefixes, pre-release tags and backported fixes to versions that look older, and none of those are in this corpus. It does not say the flagged packages are exploitable in your application, which depends on the code path, and it does not say v2 is correct in general, only that it is correct on these shapes.
