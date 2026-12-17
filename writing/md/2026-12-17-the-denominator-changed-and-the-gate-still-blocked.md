# The denominator changed and the gate still blocked eight commits in ten

*Published December 17, 2026 · Labels: Method, AppSec*

The obvious fix for a scanner that flags 86% of files is to stop scanning the repository and start scanning the change. The denominator goes from every line in the tree to the lines this commit adds, and the noise should collapse to the handful of lines a reviewer is already reading. I measured it on a real history, and the block rate did not move at all: 85.2% of files in the tree, 85.2% of commits in the diff.

## The measurement

Same scanner, unchanged, three denominators.

| scope | unit | hits | rate | would block |
|---|---|---|---|---|
| tree | 7,144 files | 105,649 | 14.8 per file | 6,085 files (85.2%) |
| diff, all added lines | 162 commits, 176,253 lines | 6,756 | 38.3 per 1,000 lines | 138 commits (85.2%) |
| diff, code files only | 12,145 lines | 2,662 | 219.2 per 1,000 lines | 53 commits (32.7%) |

The middle row is the one that matters, and it is not the result the fix predicts. The per-line rate drops by an order of magnitude, which looks like success until you read the last column: 138 of 162 commits still contain at least one hit, so a gate that refuses those pushes refuses 85.2% of them. Per-line rate and block rate are different questions, and only the second one decides whether a gate survives contact with a team.

The reason is visible in the earlier measurement: most of the hits are in Markdown. On a documentation-heavy history, most commits touch Markdown, so most commits carry a hit no matter how small the denominator gets. Scoping the scan did not change the composition of the changes.

The third row is the fix that does something. Excluding `.md`, `.log`, `.txt`, `.json`, `.rst` and `.html` from the diff drops the block rate from 85.2% to 32.7%. Note what happened to the per-line rate in the same move: it went up, from 38.3 to 219.2 hits per thousand lines, because the remaining lines are code and code is dense with long identifiers. A number that gets worse while the outcome gets better is exactly why the block rate is the number to report.

## The rule

Measure a gate by what it does to commits, not by what it does to lines:

1. **Compute the block rate on real history.** For every commit in the log, does this change contain at least one hit. That is the number a team experiences, and it is not derivable from a per-line rate.
2. **Change one denominator at a time and re-measure both.** Tree to diff, then diff to diff-with-a-file-filter. Report the block rate for each, and report the per-line rate next to it even when the two move in opposite directions.
3. **Read the composition before you tune the rule.** If most hits are in documentation, the fix is a path filter, not a threshold. Raising the entropy threshold to kill Markdown noise also kills recall on real keys, and the block rate will not tell you that it did.
4. **Report the block rate you would accept, and check the gate against it.** On this history, the best of the three scopes blocks one commit in three. That is still not a gate I would keep without changing the rule set itself.

The decision point is step 3. Scoping and filtering are cheap and they are not the same move; the measurement says which one this problem needs.

## What this does not prove

It does not say diff scoping is wrong. It says diff scoping alone was not sufficient here, on a history where 93% of added lines are documentation, and that the combination with a file filter was worth 52 percentage points of block rate. A repository that is mostly code would show a different table. And 32.7% is not a recommendation: a gate that refuses a third of legitimate commits trains people to bypass it, which is a worse outcome than the noise it replaced.
