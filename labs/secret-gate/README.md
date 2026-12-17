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
