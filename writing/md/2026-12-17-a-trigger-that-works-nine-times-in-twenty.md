# A trigger that works nine times in twenty

*Published December 17, 2026 · Labels: Method, Reproduction*

Same payload, same file, same command, twenty runs on the vulnerable build: nine of them fired. The vulnerability was real, the fix was real, and the reproduction was a coin flip.

That is worth writing about because the natural response to a failed reproduction is to check your setup, not to run it twenty times. On the vulnerable build, one attempt gives you a 55% chance of concluding the target is not vulnerable, and the wrong conclusion is the likely one.

## The observation

Twenty runs per row, measured on 2026-12-17 against two public releases of the same tool, with the payload and the command held fixed:

| run | fires |
|---|---|
| vulnerable build, unseeded | 9/20 |
| vulnerable build, fixed hash seed | 20/20 |
| fixed build, either way | 0/20 |

The cause is ordinary. The poison entry is reached only when a hash iteration happens to visit it before the lookup that would otherwise fail. Perl randomises its hash seed per process, so the iteration order changes on every run. Nothing about the payload is random; the interpreter's ordering is.

It is worse than a fixed probability. Changing an incidental string in the payload changed whether a second shape of the same bug fired at all. A reproduction is not "does it fire". It is "does it fire for this exact byte string, in this interpreter, on this run".

## Three readers, three different failures

**The person reproducing it.** They run the published steps once, see silence, and conclude the target is patched. On the vulnerable build they are more likely than not to be wrong, and they will blame their own setup.

**The person writing the regression test.** A one-shot test passes on a vulnerable build more often than it fails. A test that is green two times in three is worse than no test, because it gets trusted.

**The person attacking.** They do not care. 45% per attempt is a handful of attempts, and a failed attempt looks identical to one that would have succeeded. Nondeterminism raises the cost by a constant, not by an order of magnitude.

Detection has its own version of this. Across 40 attempts, every run wrote the same error to stderr whether it fired or not: 17 fired, 23 did not, zero silent in either group. A log rule that looks for the error therefore detects attempts reliably and detects success not at all, which is the right property for an attempt detector and the wrong one for a compromise detector.

## What to do when a reproduction fails

Four steps, in this order, before concluding "not vulnerable".

1. **Run it N times.** Twenty separates a 45% trigger from a 0% one. Report the count, not the outcome: "9/20" is a measurement, "reproduced" is a coin flip reported as a fact.
2. **Fix the seed and re-run.** `PERL_HASH_SEED=0 PERL_PERTURB_KEYS=0` for Perl, and the equivalent for the runtime in front of you. If the count goes to N/N, the trigger is order-dependent and you now have a deterministic rig. If it stays at zero, the payload is wrong for a different reason and you can stop looking at ordering.
3. **Vary the incidental strings.** Change a path, a filename, an unused field. If the answer changes, the carrier is part of the trigger, and every reproduction must ship the exact bytes rather than a description of them.
4. **Say which build.** "Fires on 13.67, silent on 13.68, 20/20 with a fixed seed" is a result. "Reproduced" is not.

And when writing it up, the nondeterminism belongs in the body of the report, not in a footnote. A reader who tries it once and fails will otherwise conclude the reporter was wrong, and the next person to look will repeat the whole exercise.

## The rig

[pair.sh](https://tawffik.github.io/labs/nondeterministic-repro/) ships with this post. It runs one carrier against two versions and asserts a table of expected outcomes rather than a single "it worked", with the hash seed and the marker path fixed so the result is stable.

Its exit codes are part of the answer: 0 when every asserted row matches, 1 on a mismatch, 2 when a version is missing. "The pair is dead" and "this is a different bug" are different conclusions and neither is a pass.

It encodes two traps, both of which produce a silent false negative:

- the Perl inside the payload must be double-quoted. `system("...")` fires, `system('...')` does not.
- the carrier must be written with `printf`, not `echo`, which collapses the escape sequences and kills the payload.

Neither trap is specific to this bug. Both are the kind of thing that makes a researcher conclude "patched" while looking at their own quoting.

## What changes in a report

A reproduction that does not say how many times it ran is not a reproduction, it is a single sample. The number belongs next to the claim, with the build and the seed, because it is the difference between a reader who can check your work and a reader who has to trust it.

The vulnerability in this post is CVE-2026-151084, a code evaluation issue in Image::ExifTool's handling of a JSON object in metadata, fixed in 13.68. The numbers above are from our own runs on both public releases; the script is the one that produced them.
