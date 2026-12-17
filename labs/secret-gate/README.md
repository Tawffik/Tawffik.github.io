# secret-gate

A secret scanner with two rules and a corpus that is half bait, so the number
you get is a false-positive rate rather than a detection rate.

    python3 gate.py --seed 3     # the corpus the rules were tuned on
    python3 gate.py --seed 11    # a different seed, same generator

Corpus, 300 files: 100 with a planted secret (AWS, GitHub, Slack, Stripe, GCP
shapes), 100 bait (sha512 integrity lines, UUID-ish request ids, an
`AKIAXXXX...` placeholder, long hex asset ids, a sentence), 100 ordinary code.

## The recorded run, one fix at a time

| pass | what changed | detected | false positives |
|---|---|---|---|
| 1 | prefix rule + entropy rule (>= 3.6 bits, length >= 20) | 100 of 100 | 73 of 200 (36.5%) |
| 2 | apply the placeholder filter to the prefix rule too | 100 of 100 | 53 of 200 (26.5%) |
| 3 | skip long hex digests and UUID-shaped tokens | 100 of 100 | 20 of 200 (10.0%) |
| 4 | strip a `sha512-` style algorithm prefix before the hex check | 100 of 100 | 0 of 200 (0.0%) |

Seed 11, the same generator with different values: 100 of 100 detected, 0 of
200 false positives.

## Why the last line is not a held-out result

A different seed from the same generator changes the values, not the shapes,
and the shapes are what the rules were tuned against. The 0.0% says the four
fixes are consistent on bait of these five kinds. It says nothing about a
repository whose bait is a different kind: a base64 of a sentence, a long
passphrase, a PEM block, a token with a prefix nobody has written a rule for.
Expect the rate on a foreign corpus to be higher, and measure it there before
quoting it.

## The held-out run: material I did not design against

The four-pass scanner, unchanged, run over six repositories on this machine
that I did not write the corpus for: ARTEX, BugBountyCI,
zero-track-harness-public, web-security-lab, finding-checker and
Agentic-Bug-Hunter-claim-grounding. Every UTF-8 text file under 200KB,
`.git` excluded.

    6 repositories
    6833 files
    102000 hits        (101996 from the entropy rule, 4 from the prefix rule)
    5875 files with at least one hit   (86.0%)
    median 3 hits per file, mean 14.9

    .md    37908
    .log   35130
    .go     8411
    .bin    5929
    .py     5604
    .json   2773

All four prefix hits are fixtures: the canonical AWS documentation key in a
test fixture, two redaction-test strings, one example key in a tutorial. Zero
live secrets in 102,000 hits.

71% of the alerts come from `.md` and `.log`: documentation and build logs.
The entropy rule is a property of text, not of secrets.

## The same scanner, two denominators

`diff_scope.py` scans the tree, then scans only the lines each commit adds
(`git log -p --unified=0 --no-merges`), then scans only the added lines in
non-documentation files. The six estate repositories are single-commit
imports, so their diff scope equals their tree scope; the blog repository has
162 commits and is where the two denominators actually differ.

    tree scope   7144 files, 105649 hits, 6085 files flagged (85.2%), 14.8 hits per file
    diff scope   162 commits, 176253 added lines, 6756 hits, 138 commits blocked (85.2%),
                 38.3 hits per 1000 added lines
    diff + code  12145 added lines, 2662 hits, 53 commits blocked (32.7%),
                 219.2 hits per 1000 added lines

Scoping to the diff changes the denominator and leaves the block rate at 85.2%,
because most of these commits touch Markdown. Adding a file-type filter takes
it to 32.7%, which is better and still not a gate anybody would keep.
