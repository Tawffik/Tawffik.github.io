# A lab is a test, not a transcript

*Published December 17, 2026 · Labels: Method, Tooling*

A walkthrough shows what happened once, on one machine, in one session. That is useful for learning a tool and useless for proving anything, because the transcript cannot fail. A lab that asserts something can fail, and the difference between the two is one design decision: every case has a fixed twin.

## The rule

A case earns the word "confirmed" only when it produces the expected verdict on a deliberately flawed build and the opposite verdict on the same build with that one flaw closed. One mutation, two builds, an asserted pair.

A case that only ever runs against the flawed build has not shown it can tell the difference. It has shown it can run.

## What the shape looks like

Six authorization cases, run against an API written for the bench, once with six seeded flaws and once with them closed:

| case | class | vulnerable build | fixed build |
|---|---|---|---|
| ZT-01 | broken object-level authorization | VULNERABLE | SECURE |
| ZT-02 | broken function-level authorization | VULNERABLE | SECURE |
| ZT-03 | tenant isolation | VULNERABLE | SECURE |
| ZT-04 | role confusion, mass assignment | VULNERABLE | SECURE |
| ZT-05 | IDOR on a list filter | VULNERABLE | SECURE |
| ZT-06 | stale authorization after a role change | VULNERABLE | SECURE |

A recorded run of the whole bench: six cases, 4.17 seconds wall clock, exit code 0, standard library only, loopback address only. The runner refuses any non-loopback target, which is the cheapest way to make sure a benchmark never becomes a scan.

## The four parts of a case

Every case in the bench has the same four parts, and leaving any one out is how a case turns back into a transcript.

1. **One mutation.** The fixed build differs from the vulnerable one by a single change: an ownership check, a role check, a tenant filter. Not a rewrite. If the two builds differ in several places, a differing verdict tells you that something matters, not what.
2. **Two builds, both run.** The assertion is the pair of verdicts, not one of them.
3. **The evidence behind the verdict.** The case returns the request, the response and the field that decided it, so a reader can disagree with the verdict without re-running the case.
4. **A line saying what it does not prove.** The bench prints one for every case. "Refused to a user who should be refused" is not the same claim as "separated by role", and the case says which one it made.

## Why this is the artifact a walkthrough cannot be

A transcript has no failure mode. If the reader follows it and gets a different result, the transcript is still the transcript, and the reader assumes they did something wrong. That is the same failure the nondeterministic reproduction post describes, one level up: a single sample presented as a method.

A bench fails loudly. Change one mutation, break one assertion, and the run exits non-zero with the row that disagreed. That is what makes it usable by someone who does not trust you: they can make it fail on purpose.

## Adding a case

The cheapest way to extend it is to take a class you already understand, write the mutation that closes it, and assert the pair. The cost is one mutation and two assertions, not a new harness.

The temptation is to add cases that all pass. Resist it: a case that has never been seen to fail is a case nobody has tested, and the bench's own mutation check exists to catch exactly that. Break the fix, confirm the case reports VULNERABLE, then put the fix back.

## Where it goes wrong

- **One build.** A bench that only runs the flawed build always agrees with you.
- **Asserting the finding instead of the pair.** "It returned 200" is not a verdict. "200 on the flawed build, 403 on the fixed one" is.
- **Mutations that touch several lines.** Then a differing verdict is unattributable and the case proves nothing about the class it names.
- **No statement of the limit.** Every verdict has one, and a case that does not say what it does not prove will be quoted as if it proved everything.

The bench is at [tawffik.github.io/labs/evidence-bench](https://tawffik.github.io/labs/evidence-bench/), with the source archive and the recorded run alongside it. It is the same shape as the pair test published with the nondeterministic reproduction post: one variable, two builds, an asserted table, and an exit code that means something.
