# A secret scanner's only useful number is its false-positive rate

*Published December 17, 2026 · Labels: Method, AppSec*

Every secret scanner catches the planted key in the blog post demonstrating it. The number that decides whether anyone keeps the scanner switched on is how often it fires on files that are fine, and that number is invisible unless the corpus you test on is mostly fine. Mine started at 36.5% and ended at 0.0%, and the interesting part is the three fixes in between and why the last zero still does not mean what it looks like.

## The artifact

`labs/secret-gate/gate.py` holds two rules and a generated corpus of 300 files: 100 with a planted secret in one of five real shapes, 100 bait that looks like a secret and is not, 100 ordinary code.

    python3 gate.py --seed 3

The bait is the point. It contains `sha512-<hex>` integrity lines, UUID-shaped request ids, an `AKIAXXXXXXXXXXXXXXXX` placeholder, 40-character hex asset ids, and one plain English sentence. Every one of those is something a naive entropy rule fires on.

## The measurement, one fix at a time

| pass | what changed | detected | false positives |
|---|---|---|---|
| 1 | prefix rule plus an entropy rule (3.6 bits, 20 characters or longer) | 100 of 100 | 73 of 200 (36.5%) |
| 2 | apply the placeholder filter to the prefix rule as well | 100 of 100 | 53 of 200 (26.5%) |
| 3 | skip long hex digests and UUID-shaped tokens | 100 of 100 | 20 of 200 (10.0%) |
| 4 | strip a `sha512-` style algorithm prefix before the hex check | 100 of 100 | 0 of 200 (0.0%) |

Detection never moved. That is the control: each fix removed a class of false positive without losing a single planted secret, so the fixes were narrow rather than a loosening of the rule.

Pass 2 is worth reading twice. The prefix rule was matching `AKIAXXXXXXXXXXXXXXXX`, a placeholder that the scanner already knew how to recognise, because the placeholder filter was only wired into the entropy rule. The bug was not in the matching, it was in which rule got the filter.

## Why the 0.0% is not a general result

I then ran the same scanner on a corpus with a different seed: 100 of 100 detected, 0 of 200 false positives. That looks like a held-out result and is not one. A different seed from the same generator changes the values and keeps the shapes, and the shapes are exactly what the four fixes were tuned against. A real repository's bait is a different set of shapes: a base64-encoded sentence, a long passphrase, a PEM block, a token with a prefix nobody wrote a rule for.

So the honest reading is: 0% on bait of these five kinds, unknown on anything else, and the number to quote is the one measured on the repository the scanner will run in.

## The rule

Before you turn on a secret scanner, measure it against bait you did not write:

1. **Build the corpus from your own repository first.** Take every file that would look suspicious to a regex and keep it: lock files, fixtures, test certificates, docs with example keys. That set is your bait, and it is more representative than any synthetic list.
2. **Plant secrets too, so both columns are real.** A corpus with no true positives cannot tell you whether the scanner works, only whether it is quiet.
3. **Report the pair, never one number.** "100% detected" and "36.5% false positive" describe the same scanner on the same run.
4. **Fix one class at a time and watch the control column.** If detection moves when you suppress a false positive, the suppression was too broad. If it does not, you have narrowed the rule.
5. **Do not quote a rate from the corpus you tuned on.** Change the generator, the repository, or the reviewer, and measure again. Expect the number to get worse, because that is what a held-out set is for.

The decision point is step 5, and it is the one I would have skipped if I had stopped at the zero.

## What this does not prove

It does not say the scanner is good: five planted shapes and five bait shapes is a fixture, not a benchmark, and a real repository has hundreds of each. It does not say 0.0% is achievable anywhere else. And it does not address the harder half of the problem, which is that a secret committed once is compromised whether or not the scanner catches it on the next commit.
