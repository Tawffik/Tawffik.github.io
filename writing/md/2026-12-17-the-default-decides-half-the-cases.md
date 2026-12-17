# The default decides half the cases, and nobody tests it

*Published December 17, 2026 · Labels: Method, AppSec*

Fail-safe defaults is the least controversial principle in application security and the one most often described rather than measured. Saying "deny by default" costs nothing; knowing how much of your own traffic lands on the default path costs one experiment. In a policy evaluator I wrote, the default decided exactly half of two hundred requests, and every one of the ones it decided was a request the rule table had nothing to say about.

## The artifact

`labs/fail-closed/policy.py` holds one rule table, three rules, and two builds of the same evaluator that differ on a single line: what to answer when no rule matches. One answers ALLOW, the other DENY. Four classes of request, fifty of each.

    python3 policy.py

## The measurement

| class | vulnerable (default ALLOW) | fixed (default DENY) |
|---|---|---|
| explicit-allow | 50 of 50 correct | 50 of 50 correct |
| explicit-deny | 50 of 50 correct | 50 of 50 correct |
| no-rule | 0 of 50 correct | 50 of 50 correct |
| malformed-rule | 0 of 50 correct | 50 of 50 correct |

100 of the 200 requests change verdict. They are exactly the two classes where the rule table has nothing to say: a request with no matching rule, and a request that matches a rule whose effect is neither allow nor deny.

The two classes that do have a matching rule are 50 of 50 in both builds. That is the control, and it is the reason the table is worth reading: the fix changed the default and nothing else. If the explicit classes had moved too, the change would have been a rewrite of rule matching wearing the name of a default.

Half is not a universal number. It is what this request mix produced, and the mix is the point: the share of traffic that lands on the default is a property of your application, not of the principle, and it is measurable before you argue about the principle.

## The rule

Measure your default before you claim it:

1. **Classify the requests, not the code.** Four classes here: a rule that allows, a rule that denies, no rule at all, and a rule that is present but unusable. The last two are the ones the default decides, and the fourth is the one people forget, because a rule that exists is not a rule that answers.
2. **Build the same table twice and change one line.** The difference between the two builds must be the default and nothing else, or the comparison measures your rewrite.
3. **Count per class, never in total.** A total of 150 of 200 correct is compatible with a broken control class and a good default; per-class counts are not.
4. **Report the default's share.** "The default decided 100 of 200 requests in this mix" is a number someone can check against their own traffic. "We deny by default" is a claim about intent.

The decision point is step 1. A malformed rule and an absent rule look the same from the outside and are the same code path here, but they arrive from different mistakes: one is a policy that was never written, the other is a policy that was written wrong, and only the second one is a bug in the policy file.

## What this does not prove

Three rules on a toy evaluator prove the shape of the test, not the security of any real system, and the 50/50 split is an artefact of how I built the mix. It also does not say DENY is always right: a fail-closed default on a path with no rules turns a missing policy into an outage, which is a real cost and the reason this decision belongs to whoever owns the service, with the share measured rather than assumed.
