# Zero of two hundred on my corpus, a hundred and two thousand on theirs

*Published December 17, 2026 · Labels: Method, AppSec*

The secret scanner from the earlier post finished at zero false positives on the corpus I built for it. Then I ran the same scanner, unchanged, over six repositories on this machine that I did not build it against: 102,000 hits on 6,833 files. The tuned number and the held-out number are the finding, and only one of them is a measurement of anything real.

## What was tuned

Four passes over a 300-file corpus of my own design: 100 planted secrets in five shapes, 100 bait files of five shapes, 100 ordinary code. Detection held at 100% through every pass while false positives fell 36.5%, 26.5%, 10.0%, 0.0%. At that point the scanner had no false positives on the material it was designed against.

## The held-out run

Six repositories, every UTF-8 text file under 200KB, `.git` excluded: ARTEX, BugBountyCI, zero-track-harness-public (private estate record), web-security-lab, finding-checker, and Agentic-Bug-Hunter-claim-grounding. Real code, real fixtures, real CI configuration, real documentation. Nothing in the corpus was drawn from them.

| | |
|---|---|
| repositories | 6 |
| files | 6,833 |
| hits | 102,000 (101,996 entropy, 4 prefix) |
| files with at least one hit | 5,875 (86.0%) |
| hits per file | median 3, mean 14.9 |

Where the alerts come from:

| extension | hits |
|---|---|
| .md | 37,908 |
| .log | 35,130 |
| .go | 8,411 |
| .bin | 5,929 |
| .py | 5,604 |
| .json | 2,773 |

Seventy-one percent of the alerts come from Markdown and log files. The entropy rule is a property of text, not a property of secrets: it fires on long identifiers, hash constants, base64 in documentation, and every line of a build log that contains a version string. On material I designed against, that rule had a 0% false-positive rate. On material I did not, it flags 86% of files.

All four prefix hits were fixtures: the canonical AWS documentation key inside a test fixture, two redaction-test strings, and one example key in a tutorial. Zero live secrets in 102,000 hits, and that is the second half of the finding: the scanner is not failing to find secrets, it is answering a question nobody asked.

## The rule

Measure the held-out number and put it beside the tuned one:

1. **Pick the held-out set before you tune, or at least before you quote.** Material you have never looked at, from sources you did not write. Here: six repositories, all text files under 200KB, `.git` excluded.
2. **Record the frame, not just the rate.** "102,000 hits on 6,833 files from six repositories' own code, fixtures and docs" is checkable. "A held-out corpus" is not. Name the sources, the file filter and the exclusions.
3. **Report the pair.** "0 of 200 on my corpus, 102,000 on theirs" is the finding. Either number alone is a lie of emphasis: the first says the scanner works, the second says it does not.
4. **Read where the hits come from before deciding what to change.** Here the answer is documentation and logs, which means the fix is not a better entropy threshold but a different denominator: check the diff at commit time, so the question becomes "is this new line a secret" rather than "is any line in this repository suspicious". That change is a design decision, and the measurement is what makes it arguable.

The decision point is step 4. The tempting fix after a wall of false positives is to raise the threshold until the noise stops, which buys quiet at the cost of recall, and the post above cannot tell you where that trade lands. The honest next measurement is the same scanner over commit diffs, and it is not in this piece.

## What this does not prove

It does not say the scanner is useless: the prefix rule found twelve candidates in 6,833 files and every one was a fixture, which is the correct behaviour for that rule and the reason it is the one worth keeping. It does not say the six repositories are clean of secrets, only that this scanner did not find any. And it does not generalise the 86% to anyone else's tree, because the composition of these six repositories is the frame: heavy on Markdown and build logs, light on generated code.
